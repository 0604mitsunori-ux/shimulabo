// 打球の計算：重力＋空気の抵抗＋回転の揚力。x=ライト側、y=センター側、z=上（m・秒）。元のページの計算を、そのまま移したもの
const K = {"M": 0.14529, "R": 0.03689, "RBAT": 0.03315, "BASE": 27.432, "PD": 18.4404, "FL": 97.536, "FC": 121.92, "SKIN": 28.956, "CD": 0.326, "EA": 0.214, "CY": 0.6096, "H0": 1.0668, "RHO": 1.2, "G": 9.80665, "SMAX": 0.5, "RSW": 0.7112, "FH": 3.0, "STD": 26.0, "STSL": 0.5, "PEXT": 1.8, "PREL": 1.8, "BMAX": 50, "FARM": 1.0, "FSPD": 7.0, "FREACT": 0.5, "GARM": 0.8, "GSPD": 4.5, "GREACT": 0.5, "GROLL": 0.7, "FJUMP": 2.6, "SLOW": [8, 5, 3, 1], "WIND": 1.0, "SWT": 0.2}, CHS = [{"k": "sorata", "n": "ドカン・ソラタ", "t": "フライを上げるタイプ", "hand": 1, "mph": 74, "att": 14, "aim": 2.2, "late": 0, "col": "#ef4444", "d": "バットを下から上へふり上げる。当たれば大きい。"}, {"k": "raina", "n": "ビシット・ライナ", "t": "ライナーのタイプ", "hand": 1, "mph": 70, "att": 7, "aim": 1.2, "late": 0, "col": "#3b82f6", "d": "バットを水平に近くふる。低くて速い打球が多い。"}, {"k": "osomi", "n": "ユルリ・オソミ", "t": "ふり遅れ気味のタイプ（左打ち）", "hand": -1, "mph": 67, "att": 10, "aim": 1.8, "late": 4, "col": "#22c55e", "d": "バットが出てくるのが少しおそい。流し打ちになりやすい。"}, {"k": "korosuke", "n": "コツン・コロスケ", "t": "ゴロを転がすタイプ", "hand": 1, "mph": 63, "att": -3, "aim": -0.4, "late": 0, "col": "#f59e0b", "d": "上からたたく。内野の間をぬくゴロをねらう。"}], PT = [{"k": "fast", "n": "ストレート", "kmh": 145, "spin": 2200}, {"k": "change", "n": "おそい球", "kmh": 122, "spin": 1500}, {"k": "curve", "n": "カーブ", "kmh": 112, "spin": -2300}, {"k": "lob", "n": "山なりの球", "kmh": 85, "spin": 0}], FLD = [{"n": "一塁手", "x": 14.71, "y": 22.64}, {"n": "二塁手", "x": 9.22, "y": 39.95}, {"n": "遊撃手", "x": -9.22, "y": 39.95}, {"n": "三塁手", "x": -14.71, "y": 22.64}, {"n": "左翼手", "x": -36.82, "y": 75.5}, {"n": "中堅手", "x": 0.0, "y": 94.0}, {"n": "右翼手", "x": 36.82, "y": 75.5}], BRL = [[98, 26, 30], [99, 25, 31], [100, 24, 33], [116, 8, 50]], EXP = [{"n": "バレル（時速161km・28°）", "v": 161, "ang": 28, "dir": 0, "spin": 1800, "air": true}, {"n": "空気なしで45°（式とくらべる）", "v": 161, "ang": 45, "dir": 0, "spin": 0, "air": false, "ground": true}, {"n": "高く上げすぎ（60°）", "v": 161, "ang": 60, "dir": 0, "spin": 1800, "air": true}, {"n": "低いライナー（12°）", "v": 170, "ang": 12, "dir": -15, "spin": 1200, "air": true}, {"n": "ゴロ（−5°）", "v": 150, "ang": -5, "dir": 8, "spin": 0, "air": true}];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
const rad = d => d * Math.PI / 180, deg = r => r * 180 / Math.PI;
const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const MPH = 0.44704, G = K.G, AREA = Math.PI * K.R * K.R, KA = K.RHO * AREA / (2 * K.M), RPM = 2 * Math.PI / 60, LIM = K.R + K.RBAT, Q = Math.PI / 4;
function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ---------- 物理（重力＋空気の抵抗＋回転の揚力） ----------
const cl = S => { S = Math.min(S, K.SMAX); return S < 0.1 ? 1.5 * S : 0.09 + 0.6 * S; };
const fenceR = phi => K.FL + (K.FC - K.FL) * Math.cos(2 * Math.min(Math.abs(phi), Q));
function acc(v, w, air, lift) {
  if (!air) return [0, 0, -G];
  const s = Math.hypot(v[0], v[1], v[2]); if (s < 1e-9) return [0, 0, -G];
  const kd = KA * K.CD * s; let ax = -kd * v[0], ay = -kd * v[1], az = -G - kd * v[2];
  if (lift) {
    const cx = w[1] * v[2] - w[2] * v[1], cy = w[2] * v[0] - w[0] * v[2], cz = w[0] * v[1] - w[1] * v[0], cm = Math.hypot(cx, cy, cz);
    if (cm > 1e-9) { const kl = KA * cl(K.R * Math.hypot(w[0], w[1], w[2]) / s) * s * s / cm; ax += kl * cx; ay += kl * cy; az += kl * cz; }
  }
  return [ax, ay, az];
}
function rk4(p, v, w, air, lift, h) {
  const a1 = acc(v, w, air, lift), a2 = acc([v[0] + a1[0] * h / 2, v[1] + a1[1] * h / 2, v[2] + a1[2] * h / 2], w, air, lift),
    a3 = acc([v[0] + a2[0] * h / 2, v[1] + a2[1] * h / 2, v[2] + a2[2] * h / 2], w, air, lift), a4 = acc([v[0] + a3[0] * h, v[1] + a3[1] * h, v[2] + a3[2] * h], w, air, lift);
  for (let i = 0; i < 3; i++) { const nv = v[i] + (a1[i] + 2 * a2[i] + 2 * a3[i] + a4[i]) * h / 6; p[i] += (v[i] + nv) / 2 * h; v[i] = nv; }
}
// o: {v(秒速m), ang, dir, spin(毎分のバックスピン) または w[3], h0, y0, air, lift}
function flight(o) {
  const e = rad(o.ang), d = rad(o.dir || 0);
  let p = [0, o.y0 || 0, o.h0 == null ? K.H0 : o.h0];
  const v = [o.v * Math.cos(e) * Math.sin(d), o.v * Math.cos(e) * Math.cos(d), o.v * Math.sin(e)];
  const w = o.w || [(o.spin || 0) * RPM * Math.cos(d), -(o.spin || 0) * RPM * Math.sin(d), 0];
  const air = o.air !== false, lift = air && o.lift !== false, h = 0.002, pts = [[0, p[0], p[1], p[2]]], sx = p[0], sy = p[1];
  let t = 0, apex = p[2], apexT = 0, n = 0, fence = null, Tvis = null, wall = false, r0 = Math.hypot(p[0], p[1]);
  while (true) {
    const q = [p[0], p[1], p[2]]; rk4(p, v, w, air, lift, h); t += h;
    const r1 = Math.hypot(p[0], p[1]);
    if (!fence && p[1] > 0) {
      const ph = Math.atan2(p[0], p[1]), Rf = fenceR(ph);
      if (r1 >= Rf) {
        const f = clamp((Rf - r0) / ((r1 - r0) || 1), 0, 1);
        fence = { t: t - h + h * f, z: q[2] + (p[2] - q[2]) * f, phi: ph, r: Rf, fair: Math.abs(ph) <= Q };
        if (!o.open && fence.fair && fence.z > 0 && fence.z <= K.FH) { p = [q[0] + (p[0] - q[0]) * f, q[1] + (p[1] - q[1]) * f, fence.z]; t = fence.t; wall = true; pts.push([t, p[0], p[1], p[2]]); break; }
      }
    }
    if (fence && Tvis == null && p[1] > 0) { const dr = r1 - fenceR(Math.atan2(p[0], p[1])); if (dr >= 0 && dr <= K.STD && p[2] <= K.FH + dr * K.STSL) Tvis = t; }
    if (p[2] > apex) { apex = p[2]; apexT = t; }
    if (p[2] <= 0 && v[2] < 0) { const f = q[2] / ((q[2] - p[2]) || 1); p = [q[0] + (p[0] - q[0]) * f, q[1] + (p[1] - q[1]) * f, 0]; t -= h * (1 - f); pts.push([t, p[0], p[1], 0]); break; }
    if (++n % 5 === 0) pts.push([t, p[0], p[1], p[2]]);
    if (t > 15) { pts.push([t, p[0], p[1], p[2]]); break; }
    r0 = r1;
  }
  return { o, pts, T: t, Tvis: Tvis == null ? t : Math.min(Tvis, t), sx, sy, xe: p[0], ye: p[1], ze: p[2], dist: Math.hypot(p[0], p[1]), apex, apexT, fence, wall, vEnd: Math.hypot(v[0], v[1], v[2]), vhEnd: Math.hypot(v[0], v[1]), ang: o.ang, dir: o.dir || 0, v0: o.v, w };
}
function posAt(F, t) {
  const a = F.pts; if (t <= 0) return a[0]; if (t >= F.T) return a[a.length - 1];
  let lo = 0, hi = a.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (a[m][0] <= t) lo = m; else hi = m; }
  const f = (t - a[lo][0]) / ((a[hi][0] - a[lo][0]) || 1); return [t, lerp(a[lo][1], a[hi][1], f), lerp(a[lo][2], a[hi][2], f), lerp(a[lo][3], a[hi][3], f)];
}
const kindOf = a => a < 10 ? 'g' : a <= 25 ? 'l' : a <= 50 ? 'f' : 'p';
const KIND = { g: 'ゴロ', l: 'ライナー', f: 'フライ', p: 'ポップフライ' };
// 判定（守る人の動きはゲーム用の設定）
function judge(F) {
  const type = kindOf(F.ang);
  if (F.fence) return { res: F.fence.fair ? (F.wall ? 'fence' : 'hr') : 'foul', type, by: -1 };
  if (F.ye <= 0 || Math.abs(Math.atan2(F.xe, F.ye)) > Q) return { res: 'foul', type, by: -1 };
  if (type === 'g') {
    const dl = Math.hypot(F.xe - F.sx, F.ye - F.sy), dr = rad(F.dir), ux = dl > 0.01 ? (F.xe - F.sx) / dl : Math.sin(dr), uy = dl > 0.01 ? (F.ye - F.sy) / dl : Math.cos(dr);
    let by = -1, sOut = 1e9;
    for (let i = 0; i < 4; i++) {
      const fx = FLD[i].x - F.sx, fy = FLD[i].y - F.sy, along = fx * ux + fy * uy, perp = Math.abs(fx * uy - fy * ux); if (along <= 0) continue;
      let t, z = 0; if (along <= dl) { t = F.T * along / (dl || 1); z = posAt(F, t)[3]; } else t = F.T + (along - dl) / Math.max(2, K.GROLL * F.vhEnd);
      if (z > K.FJUMP) continue;
      if (perp <= K.GARM + K.GSPD * Math.max(0, t - K.GREACT) && along < sOut) { by = i; sOut = along; }
    }
    return by >= 0 ? { res: 'gout', type, by, sOut, ux, uy, dl } : { res: 'ghit', type, by: -1, ux, uy, dl };
  }
  let by = -1, best = 1e9;
  for (let i = 0; i < FLD.length; i++) { const m = Math.hypot(FLD[i].x - F.xe, FLD[i].y - F.ye) - (K.FARM + K.FSPD * Math.max(0, F.T - K.FREACT)); if (m <= 0 && m < best) { best = m; by = i; } }
  return by >= 0 ? { res: type === 'l' ? 'liner' : type === 'p' ? 'pop' : 'fly', type, by } : { res: 'hit', type, by: -1 };
}
const RES = { hr: 'ホームラン！', fence: 'フェンス直撃のヒット', hit: 'ヒット', fly: 'フライ（アウト）', liner: 'ライナー（アウト）', pop: 'ポップフライ（アウト）', gout: 'ゴロ（アウト）', ghit: 'ゴロのヒット', foul: 'ファウル', miss: '空振り', look: '見送り' };
const RCOL = { hr: '#ef4444', fence: '#22c55e', hit: '#22c55e', ghit: '#22c55e', fly: '#94a3b8', liner: '#94a3b8', pop: '#94a3b8', gout: '#94a3b8', foul: '#facc15' };
const isHit = r => r === 'hr' || r === 'fence' || r === 'hit' || r === 'ghit';
// ピッチャーの球：打つ点（本塁の前 K.CY）で高さ zt を通るように投げる
const PCACHE = {};
function pitchSim(pt, zt) {
  const key = pt.k + '|' + zt.toFixed(3); if (PCACHE[key]) return PCACHE[key];
  const v0 = pt.kmh / 3.6, w = [-pt.spin * RPM, 0, 0], y0 = K.PD - K.PEXT;
  const run = a => {
    const p = [0, y0, K.PREL], v = [0, -v0 * Math.cos(a), v0 * Math.sin(a)], pts = [[0, p[1], p[2]]]; let t = 0, n = 0;
    while (p[1] > K.CY && t < 3) {
      const q1 = p[1], q2 = p[2]; rk4(p, v, w, true, true, 0.002); t += 0.002;
      if (p[1] <= K.CY) { const f = (q1 - K.CY) / (q1 - p[1]); p[2] = q2 + (p[2] - q2) * f; p[1] = K.CY; t -= 0.002 * (1 - f); }
      if (++n % 5 === 0 || p[1] <= K.CY) pts.push([t, p[1], p[2]]);
      if (p[2] < 0) break;
    }
    return { T: t, z: p[2], pts, vp: Math.hypot(v[1], v[2]), desc: deg(Math.atan2(-v[2], -v[1])), ve: [v[1], v[2]] };
  };
  let lo = rad(-12), hi = rad(20); for (let i = 0; i < 40; i++) { const mid = (lo + hi) / 2; if (run(mid).z < zt) lo = mid; else hi = mid; }
  const r = run(hi); r.pt = pt; r.zt = zt; r.v0 = v0; return (PCACHE[key] = r);
}
function pitchPos(P, t) {
  const a = P.pts; if (t <= 0) return [0, a[0][1], a[0][2]];
  if (t >= P.T) { const e = t - P.T; return [0, K.CY + P.ve[0] * e, Math.max(0.05, P.zt + P.ve[1] * e - G * e * e / 2)]; }
  let lo = 0, hi = a.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (a[m][0] <= t) lo = m; else hi = m; }
  const f = (t - a[lo][0]) / ((a[hi][0] - a[lo][0]) || 1); return [0, lerp(a[lo][1], a[hi][1], f), lerp(a[lo][2], a[hi][2], f)];
}
// バットとボールの衝突。E：中心より何m下をたたくか。beta：バットの向きのずれ°（＋で早い）
function contact(o) {
  if (Math.abs(o.E) >= LIM * 0.98 || Math.abs(o.beta) > K.BMAX) return null;
  const b = rad(o.beta), psi = Math.asin(o.E / LIM), al = rad(o.att), de = rad(o.desc), vb = o.mph * MPH;
  const nh = [-Math.sin(b), Math.cos(b)], n = [Math.cos(psi) * nh[0], Math.cos(psi) * nh[1], Math.sin(psi)];
  const vbat = [vb * Math.cos(al) * nh[0], vb * Math.cos(al) * nh[1], vb * Math.sin(al)], vball = [0, -o.vp * Math.cos(de), -o.vp * Math.sin(de)];
  const dot = (a, c) => a[0] * c[0] + a[1] * c[1] + a[2] * c[2];
  const pn = -dot(vball, n), bn = dot(vbat, n), on = K.EA * pn + (1 + K.EA) * bn; if (pn + bn <= 0 || on <= 0) return null;
  const u = [vball[0] - vbat[0], vball[1] - vbat[1], vball[2] - vbat[2]], un = dot(u, n), ut = [u[0] - un * n[0], u[1] - un * n[1], u[2] - un * n[2]];
  const vo = [0, 1, 2].map(i => on * n[i] + vball[i] + pn * n[i] - (2 / 7) * ut[i]), c = 5 / (7 * K.R);
  const w = [c * (n[1] * ut[2] - n[2] * ut[1]), c * (n[2] * ut[0] - n[0] * ut[2]), c * (n[0] * ut[1] - n[1] * ut[0])];
  if (o.hand < 0) { vo[0] = -vo[0]; w[1] = -w[1]; w[2] = -w[2]; }
  const v = Math.hypot(vo[0], vo[1], vo[2]), dir = Math.atan2(vo[0], vo[1]);
  return { v, ang: deg(Math.asin(vo[2] / v)), dir: deg(dir), w, rpm: Math.hypot(w[0], w[1], w[2]) / RPM, back: (w[0] * Math.cos(dir) - w[1] * Math.sin(dir)) / RPM, beta: o.beta };
}
const betaOf = (ch, ms) => -deg(ch.mph * MPH / K.RSW * ms / 1000);
function swingCalc(o) {   // {timingMs, heightCm, ch, pt, zt}
  const ch = o.ch || CHS[0], pt = o.pt || PT[0], zt = o.zt == null ? 0.9 : o.zt, P = pitchSim(pt, zt);
  const c = contact({ vp: P.vp, desc: P.desc, mph: ch.mph, att: ch.att, E: (o.heightCm == null ? ch.aim : o.heightCm) / 100, beta: betaOf(ch, o.timingMs || 0), hand: ch.hand });
  if (!c) return { ok: false, P, ch };
  const F = flight({ v: c.v, ang: c.ang, dir: c.dir, w: c.w, h0: zt, y0: K.CY });
  return { ok: true, c, F, J: judge(F), P, ch };
}
function barrelRange(mph) {
  if (mph < BRL[0][0]) return null; const L = BRL[BRL.length - 1]; if (mph >= L[0]) return [L[1], L[2]];
  for (let i = 0; i < BRL.length - 1; i++) { const a = BRL[i], b = BRL[i + 1]; if (mph >= a[0] && mph <= b[0]) { const f = (mph - a[0]) / (b[0] - a[0]); return [lerp(a[1], b[1], f), lerp(a[2], b[2], f)]; } }
  return null;
}
const isBarrel = (v, ang) => { const r = barrelRange(v / MPH); return !!r && ang >= r[0] && ang <= r[1]; };
function bestAngle(v, spin, air, h0) {
  let b = [0, 0]; for (let a = 5; a <= 60; a += 0.5) { const d = flight({ v, ang: a, spin, air, h0, open: true }).dist; if (d > b[1]) b = [a, d]; } return b;
}

export { K, CHS, PT, FLD, BRL, EXP, MPH, RPM, Q, LIM, clamp, lerp, rad, deg, sm, rng, fenceR, flight, posAt, kindOf, KIND, judge, RES, RCOL, isHit, pitchSim, pitchPos, contact, betaOf, swingCalc, barrelRange, isBarrel, bestAngle };
