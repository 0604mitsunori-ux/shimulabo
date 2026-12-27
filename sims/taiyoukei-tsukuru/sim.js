// 太陽系づくりの計算（星・惑星の数字、重力、ぶつかり方）。元のページの計算をそのまま移したもの
const D = {"GM": 39.47510989565701, "KMS": 4.740537936978731, "ME_MS": 3.0024140012070006e-06, "RSUN_AU": 0.0046504010695187165, "stars": [{"k": "m4", "n": "赤い小さな星", "sp": "M4型", "m": 0.23, "T": 3210.0, "L": 0.007244359600749898, "R": 0.274, "col": "#ff7448", "clamp": false, "hz": {"rv": 0.06938294364962232, "mg": 0.09180637264098328, "xg": 0.1770356059862462, "em": 0.1841158398018227}}, {"k": "k5", "n": "オレンジの星", "sp": "K5型", "m": 0.7, "T": 4440.0, "L": 0.17378008287493754, "R": 0.701, "col": "#ffb267", "clamp": false, "hz": {"rv": 0.32922553318486275, "mg": 0.4356242002491363, "xg": 0.7973901211936273, "em": 0.8292595419095613}}, {"k": "g2", "n": "太陽とおなじ星", "sp": "G2型", "m": 1.0, "T": 5772.0, "L": 1.0, "R": 1.0, "col": "#fff0c2", "clamp": false, "hz": {"rv": 0.7507653675851778, "mg": 0.993393098610988, "xg": 1.7066522071245054, "em": 1.7748136538323651}}, {"k": "f5", "n": "白い星", "sp": "F5型", "m": 1.33, "T": 6550.0, "L": 3.630780547701014, "R": 1.473, "col": "#f4f6ff", "clamp": false, "hz": {"rv": 1.3884305791050338, "mg": 1.8371317476792508, "xg": 3.0566343117219814, "em": 3.1786734576909685}}, {"k": "a5", "n": "青白い大きな星", "sp": "A5型", "m": 1.88, "T": 8100.0, "L": 12.302687708123818, "R": 1.785, "col": "#b9d0ff", "clamp": true, "hz": {"rv": 2.50651861450616, "mg": 3.3165504988620182, "xg": 5.411707230869754, "em": 5.627733278377864}}], "types": {"rock": {"n": "岩石の星", "e": "🪨", "sizes": [{"n": "火星の重さ", "me": 0.10753768844221107}, {"n": "地球の重さ", "me": 1.0}, {"n": "地球の5倍", "me": 5.0}]}, "gas": {"n": "ガスの巨大な星", "e": "🪐", "sizes": [{"n": "土星の重さ", "me": 95.14237855946399}, {"n": "木星の重さ", "me": 317.92294807370183}, {"n": "木星の3倍", "me": 953.7688442211055}]}, "ice": {"n": "氷の星", "e": "🧊", "sizes": [{"n": "天王星の重さ", "me": 14.539363484087103}, {"n": "海王星の重さ", "me": 17.085427135678394}, {"n": "海王星の2倍", "me": 34.17085427135679}]}, "comet": {"n": "彗星（すいせい）", "e": "☄️", "sizes": []}}, "vesc": {"rock": [11.2, 1.0], "gas": [59.5, 317.92294807370183], "ice": [23.5, 17.085427135678394]}, "BREAK_K": 2.0, "BOTH_K": 0.5, "RC_EARTH": 0.008, "STAR_X": 6.0, "MARK": 100, "real": [{"n": "水星", "type": "rock", "me": 0.05527638190954774, "a": 0.3870320855614973, "P": 0.24093086926762491, "col": "#b9a89a", "ring": false}, {"n": "金星", "type": "rock", "me": 0.8157453936348409, "a": 0.7232620320855615, "P": 0.6151950718685831, "col": "#e8c987", "ring": false}, {"n": "地球", "type": "rock", "me": 1.0, "a": 1.0, "P": 0.9998631074606434, "col": "#4f9dff", "ring": false}, {"n": "火星", "type": "rock", "me": 0.10753768844221107, "a": 1.5240641711229947, "P": 1.8809034907597535, "col": "#e0673c", "ring": false}, {"n": "木星", "type": "gas", "me": 317.92294807370183, "a": 5.203877005347594, "P": 11.85763175906913, "col": "#d9a877", "ring": false}, {"n": "土星", "type": "gas", "me": 95.14237855946399, "a": 9.572192513368984, "P": 29.423682409308693, "col": "#e6cf94", "ring": true}, {"n": "天王星", "type": "ice", "me": 14.539363484087103, "a": 19.164438502673796, "P": 83.74811772758385, "col": "#9fe3e6", "ring": false}, {"n": "海王星", "type": "ice", "me": 17.085427135678394, "a": 30.180481283422463, "P": 163.72347707049965, "col": "#6f8dff", "ring": false}]};
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, TAU = Math.PI * 2;
function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const R0 = rng(20261209);

// ---------- 定数（出どころは記事の「参考にした資料」。値は生成スクリプトから入る） ----------
const GM = D.GM, KMS = D.KMS, STARS = D.stars, TYPES = D.types, MARK = D.MARK;
const SUN = STARS.find(s => s.k === 'g2');
const isP = b => b.type === 'rock' || b.type === 'gas' || b.type === 'ice';
const PAL = { gas: ['#d9a877', '#e6cf94', '#c98f6b', '#e2b48c'], ice: ['#9fe3e6', '#7fb2ff', '#b6f0ff', '#8fd0ff'], rock: ['#c2a58c'], comet: ['#e8f6ff'], debris: ['#fbbf24'] };
const MAX_P = 20, MAX_C = 10, MAX_D = 40;

export const ev = {};
// ---------- 状態 ----------
const st = { star: SUN, t: 0, play: true, speed: 1, warpTo: 0, placed: 0, merged: 0, broken: 0, fell: 0, escaped: 0, res: null, mark: MARK,
  type: 'rock', size: 1, viewR: 3, viewRT: 3, flare: 0, shake: 0, banner: 99, note: '', noteN: 0 };
let B = [], UID = 0, dirty = true, nextDt = 1e-3, hist = [], FX = [], TT = 0;
let GMs = GM, SC = 1, RC_K = D.RC_EARTH, R_STAR = .03, ESC_R = 45;
const nameN = { rock: 0, gas: 0, ice: 0, comet: 0 };
const defView = () => st.star.hz.xg * 1.75;
const zone = r => r < st.star.hz.mg ? -1 : r > st.star.hz.xg ? 1 : 0;
const rcOf = b => b.m ? RC_K * Math.cbrt(Math.max(b.me, .1)) : RC_K * .25;
const vescOf = b => { const v = D.vesc[b.type]; return v[0] * Math.cbrt(b.me / v[1]); };
const periodAt = r => TAU * Math.sqrt(r * r * r / GMs);
const vcirc = r => Math.sqrt(GMs / r);
function orbitOf(b) { const r = Math.hypot(b.x, b.y), v2 = b.vx * b.vx + b.vy * b.vy, E = v2 / 2 - GMs / r; if (E >= 0) return { r, bound: false, P: Infinity, a: Infinity }; const a = -GMs / (2 * E); return { r, bound: true, a, P: periodAt(a) }; }

function note(s) { st.note = s; st.noteN++; ev.note?.(s); }
function setStar(k, keepView) {
  const s = STARS.find(x => x.k === k) || SUN; st.star = s; GMs = GM * s.m; SC = s.hz.mg / SUN.hz.mg; RC_K = D.RC_EARTH * SC; R_STAR = s.R * D.RSUN_AU * D.STAR_X; ESC_R = 45 * SC;
  dirty = true; st.flare = 1; if (!keepView) st.viewRT = B.length ? Math.max(defView(), fitR()) : defView();
  ev.star?.();
}
function add(o) {
  const b = Object.assign({ id: ++UID, name: '', type: 'rock', me: 1, x: 0, y: 0, vx: 0, vy: 0, ax: 0, ay: 0, px: o.x, py: o.y, col: '#aaa', real: false, ring: false, trail: [], tx: o.x, ty: o.y, dead: false, born: st.t, seed: R0() * 1000, life: Infinity }, o);
  b.m = isP(b) ? b.me * D.ME_MS : 0; B.push(b); dirty = true; return b;
}
function place(x, y, vx, vy, type, size, quiet) {
  type = TYPES[type] ? type : 'rock';
  const r = Math.hypot(x, y);
  if (r < R_STAR * 1.5) { note('⭐ 星に近すぎて置けません。もう少しはなれた場所に置いてみよう。'); return null; }
  if (type === 'comet') { if (B.filter(b => b.type === 'comet').length >= MAX_C) { note('☄️ 彗星は' + MAX_C + '個まで置けます。'); return null; } }
  else if (B.filter(isP).length >= MAX_P) { note('🪐 惑星は' + MAX_P + '個まで置けます。「1つもどす」か「ぜんぶ消す」で場所をあけよう。'); return null; }
  const T = TYPES[type], sz = T.sizes[clamp(size | 0, 0, Math.max(0, T.sizes.length - 1))];
  const n = ++nameN[type], pal = PAL[type];
  const b = add({ x, y, vx, vy, type, me: sz ? sz.me : 0, name: (type === 'comet' ? '彗星' : type === 'gas' ? 'ガスの星' : T.n) + n, col: pal[(n - 1) % pal.length], ring: type === 'gas' && size === 0 });
  if (isP(b)) st.placed++;
  hist.push(b.id);
  fx('ring', x, y, { col: '#ffffff', dur: .6, r: 26 });
  if (!quiet) { const o = orbitOf(b); note(`${T.e} ${b.name}を置きました（速さ 秒速${(Math.hypot(vx, vy) * KMS).toFixed(1)}km・${o.bound ? '1周 ' + fyr(o.P) : '飛び去るコース'}）。`); }
  return b;
}
function placeCirc(r, ang, type, size, quiet, k) { const x = Math.cos(ang) * r, y = Math.sin(ang) * r, v = vcirc(r) * (k == null ? 1 : k); return place(x, y, y / r * v, -x / r * v, type, size, quiet); }
function clearAll() { B = []; hist = []; FX = []; st.t = 0; st.placed = st.merged = st.broken = st.fell = st.escaped = 0; st.res = null; st.mark = MARK; st.warpTo = 0; st.banner = 99; nameN.rock = nameN.gas = nameN.ice = nameN.comet = 0; dirty = true; }
function resetAll() { clearAll(); st.viewRT = defView(); st.play = true; note('🗑 ぜんぶ消しました。画面をタップかドラッグして、星を置いてみよう。'); }
function real() {
  clearAll(); setStar('g2', true);
  D.real.forEach((p, i) => { const ang = i * 2.399963 + .6, v = vcirc(p.a), x = Math.cos(ang) * p.a, y = Math.sin(ang) * p.a; add({ x, y, vx: y / p.a * v, vy: -x / p.a * v, type: p.type, me: p.me, name: p.n, col: p.col, real: true, ring: p.ring }); st.placed++; });
  st.viewRT = fitR(); st.play = true;
  note('🌍 本物の太陽系を置きました（水星〜海王星の8個）。名前のボタンで、そばまで近づけます。');
}
function undo() {
  while (hist.length) { const id = hist.pop(), i = B.findIndex(b => b.id === id); if (i >= 0) { const b = B[i]; B.splice(i, 1); if (isP(b)) st.placed--; dirty = true; note('↩ ' + b.name + 'をとりのぞきました。'); return; } }
  note('↩ もどせる星がありません。');
}
function fitR() { let m = 0; for (const b of B) if (b.type !== 'debris') m = Math.max(m, Math.hypot(b.x, b.y)); return clamp(m * 1.12, defView() * .5, 60 * SC * 4); }

// ---------- 重力の計算（リープフロッグ法。きざみは、いちばん短い「1周の時間」の1/240） ----------
function accel() {
  const n = B.length; let pm = Infinity;
  for (let i = 0; i < n; i++) { const b = B[i], r2 = b.x * b.x + b.y * b.y, r = Math.sqrt(r2), k = -GMs / (r2 * r); b.ax = b.x * k; b.ay = b.y * k; const p = r2 * r / GMs; if (p < pm) pm = p; }
  for (let i = 0; i < n; i++) {
    const a = B[i];
    for (let j = i + 1; j < n; j++) {
      const c = B[j]; if (!a.m && !c.m) continue;
      const dx = c.x - a.x, dy = c.y - a.y, d2 = dx * dx + dy * dy + 1e-18, d = Math.sqrt(d2), inv = GM / (d2 * d);
      a.ax += dx * inv * c.m; a.ay += dy * inv * c.m; c.ax -= dx * inv * a.m; c.ay -= dy * inv * a.m;
      const p = d2 * d / (GM * (a.m + c.m)); if (p < pm) pm = p;
    }
  }
  nextDt = clamp(Math.sqrt(pm) * TAU / 240, 5e-6, .02);
}
function segMin(x0, y0, x1, y1) { const dx = x1 - x0, dy = y1 - y0, l2 = dx * dx + dy * dy; let t = l2 ? -(x0 * dx + y0 * dy) / l2 : 0; t = clamp(t, 0, 1); return Math.hypot(x0 + dx * t, y0 + dy * t); }
function stepOnce(dt) {
  const n = B.length, h = dt / 2;
  for (let i = 0; i < n; i++) { const b = B[i]; b.vx += b.ax * h; b.vy += b.ay * h; b.px = b.x; b.py = b.y; b.x += b.vx * dt; b.y += b.vy * dt; }
  accel();
  for (let i = 0; i < n; i++) { const b = B[i]; b.vx += b.ax * h; b.vy += b.ay * h; }
  st.t += dt;
  let ch = false; const spawn = [];
  for (let i = 0; i < n; i++) {
    const b = B[i];
    if (b.life < st.t) { b.dead = true; ch = true; continue; }
    if (segMin(b.px, b.py, b.x, b.y) < R_STAR) { fall(b); ch = true; continue; }
    const r2 = b.x * b.x + b.y * b.y;
    if (r2 > ESC_R * ESC_R) { const r = Math.sqrt(r2); if ((b.vx * b.vx + b.vy * b.vy) / 2 - GMs / r > 0 || r > ESC_R * 20) { escape(b); ch = true; continue; } }
    const dx = b.x - b.tx, dy = b.y - b.ty; if (dx * dx + dy * dy > r2 * 3.2e-4) { const t = b.trail, mx = b.type === 'debris' ? 60 : b.type === 'comet' ? 520 : 660; t.push(b.x, b.y); if (t.length > mx) t.splice(0, 2); b.tx = b.x; b.ty = b.y; }
  }
  for (let i = 0; i < n; i++) {
    const a = B[i]; if (a.dead) continue;
    for (let j = i + 1; j < n; j++) {
      const c = B[j]; if (c.dead || (!a.m && !c.m)) continue;
      const rs = rcOf(a) + rcOf(c), dx = a.x - c.x, dy = a.y - c.y;
      if (segMin(a.px - c.px, a.py - c.py, dx, dy) < rs) { hit(a, c, spawn); ch = true; if (a.dead) break; }
    }
  }
  if (ch || spawn.length) { B = B.filter(b => !b.dead); for (const s of spawn) add(s); accel(); dirty = false; }
}
function fall(b) {
  b.dead = true; if (b.type === 'debris') return;
  st.flare = 1; fx('ring', 0, 0, { col: st.star.col, dur: .9, r: 70 }); fx('flash', 0, 0, { col: '#fff7d6', dur: .5, r: 60 }); sparks(0, 0, 18, st.star.col, 120);
  if (isP(b)) { st.fell++; st.shake = Math.max(st.shake, 5); }
  note(`🔥 ${b.name}が、星に落ちてのみこまれました。`); fx('text', b.px, b.py, { txt: '星に落ちた！', col: '#fdba74', dur: 1.8 });
}
function escape(b) {
  b.dead = true; if (b.type === 'debris') return;
  if (isP(b)) st.escaped++;
  note(`💨 ${b.name}が、遠くへ飛び去りました。`); fx('text', b.x, b.y, { txt: b.name + ' 飛び去った', col: '#93c5fd', dur: 2.2 });
}
function debris(x, y, vx, vy, rs, vrel, col, spawn) {
  const have = B.filter(b => b.type === 'debris' && !b.dead).length + spawn.length, n = Math.min(10, MAX_D - have), P = periodAt(Math.hypot(x, y));
  for (let i = 0; i < n; i++) { const a = R0() * TAU, k = vrel * (.15 + .35 * R0()); spawn.push({ x: x + Math.cos(a) * rs * 1.5, y: y + Math.sin(a) * rs * 1.5, vx: vx + Math.cos(a) * k, vy: vy + Math.sin(a) * k, type: 'debris', me: 0, name: '破片', col: col, life: st.t + P * (1.5 + R0() * 5) }); }
}
function hit(a, c, spawn) {
  if (!a.m || !c.m) { const s = a.m ? c : a, big = a.m ? a : c; s.dead = true; fx('flash', s.x, s.y, { col: '#e0f2fe', dur: .35, r: 16 }); sparks(s.x, s.y, 8, '#bae6fd', 70); if (s.type === 'comet') note(`☄️ ${s.name}が、${big.name}にぶつかりました。`); return; }
  const big = a.m >= c.m ? a : c, sm = big === a ? c : a, M = a.m + c.m;
  const vrelAU = Math.hypot(a.vx - c.vx, a.vy - c.vy), vrel = vrelAU * KMS, ve = vescOf(big);
  const cx = (a.x * a.m + c.x * c.m) / M, cy = (a.y * a.m + c.y * c.m) / M, cvx = (a.vx * a.m + c.vx * c.m) / M, cvy = (a.vy * a.m + c.vy * c.m) / M, rs = rcOf(a) + rcOf(c);
  if (vrel <= D.BREAK_K * ve) {
    big.x = cx; big.y = cy; big.vx = cvx; big.vy = cvy; big.me += sm.me; big.m += sm.m; sm.dead = true; st.merged++;
    fx('flash', cx, cy, { col: '#fff3c4', dur: .55, r: 46 }); fx('ring', cx, cy, { col: '#fde68a', dur: .8, r: 60 }); sparks(cx, cy, 22, '#fde68a', 110); st.shake = Math.max(st.shake, 4);
    note(`💥 ${big.name}と${sm.name}がぶつかって合体！（秒速${vrel.toFixed(1)}km）重さは地球の${fme(big.me)}倍に。`); fx('text', cx, cy, { txt: '合体！', col: '#fde68a', dur: 1.6 });
  } else {
    const both = sm.m / big.m > D.BOTH_K;
    sm.dead = true; st.broken++; debris(cx, cy, cvx, cvy, rs, vrelAU, colOf(sm), spawn);
    if (both) { big.dead = true; st.broken++; debris(cx, cy, cvx, cvy, rs, vrelAU, colOf(big), spawn); }
    fx('flash', cx, cy, { col: '#ffffff', dur: .7, r: 80 }); fx('ring', cx, cy, { col: '#fca5a5', dur: 1.1, r: 110 }); fx('ring', cx, cy, { col: '#fde68a', dur: .7, r: 60 }); sparks(cx, cy, 44, '#fdba74', 190); st.shake = Math.max(st.shake, 9);
    note(both ? `💥 ${big.name}と${sm.name}がはげしくぶつかって、両方とも破片に！（秒速${vrel.toFixed(1)}km）` : `💥 ${sm.name}が${big.name}にはげしくぶつかって、破片に！（秒速${vrel.toFixed(1)}km）`);
    fx('text', cx, cy, { txt: '破片に！', col: '#fca5a5', dur: 1.8 });
  }
}
function countHZ() { let n = 0, rk = 0; for (const b of B) if (isP(b) && zone(Math.hypot(b.x, b.y)) === 0) { n++; if (b.type === 'rock') rk++; } return [n, rk]; }
function advance(yrs, budget) {
  if (!B.length) return 0;
  if (dirty) { accel(); dirty = false; }
  let left = yrs, n = 0; const t0 = performance.now();
  while (left > 1e-12 && B.length) {
    let dt = Math.min(left, nextDt);
    if (st.t < st.mark && st.t + dt >= st.mark) dt = Math.max(st.mark - st.t, 1e-10);
    stepOnce(dt); left -= dt;
    if (st.t >= st.mark - 1e-9) {
      st.t = st.mark; const hz = countHZ(); st.res = { year: st.mark, left: B.filter(isP).length, placed: st.placed, hz: hz[0], hzRock: hz[1], merged: st.merged, broken: st.broken, fell: st.fell, escaped: st.escaped };
      st.mark += MARK; st.banner = 0; for (let i = 0; i < 5; i++) fx('ring', 0, 0, { col: ['#a7f3d0', '#fde68a', '#bfdbfe'][i % 3], dur: .9 + i * .25, r: 90 + i * 50 });
    }
    if (budget && (++n & 15) === 0 && performance.now() - t0 > budget) break;
  }
  return yrs - left;
}

const hex = s => [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)];
function colOf(b) { if (b.real || b.type !== 'rock') return b.col; const z = zone(Math.hypot(b.x, b.y)); return z < 0 ? '#e2703f' : z > 0 ? '#cfe3f2' : '#3f8cff'; }
// 置く前の道すじの予想（星の重力だけで計算）
function predict(x, y, vx, vy) {
  const pts = [x, y], o = orbitOf({ x, y, vx, vy }); let t = 0, hit = false; const lim = st.viewR * 6;
  for (let i = 0; i < 900; i++) {
    const r = Math.hypot(x, y); if (r < R_STAR) { hit = true; break; } if (r > lim) break;
    const dt = periodAt(r) / 90, k = -GMs / (r * r * r); vx += x * k * dt; vy += y * k * dt; x += vx * dt; y += vy * dt; t += dt; pts.push(x, y);
    if (o.bound && t > o.P * 1.02) break;
  }
  return { pts, hit, bound: o.bound, P: o.P };
}
const fyr = p => !isFinite(p) ? '—' : p < 1 ? Math.round(p * 365.25) + '日' : p < 10 ? p.toFixed(2) + '年' : p < 100 ? p.toFixed(1) + '年' : Math.round(p).toLocaleString('ja-JP') + '年';
const fau = v => (v < .1 ? v.toFixed(3) : v < 10 ? v.toFixed(2) : v.toFixed(1)) + 'au';
const fme = v => v < .1 ? v.toFixed(3) : v < 10 ? v.toFixed(2) : v < 100 ? v.toFixed(1) : Math.round(v).toLocaleString('ja-JP');
const fbai = v => v < .01 ? v.toFixed(4) : v < .1 ? v.toFixed(3) : v < 10 ? v.toFixed(2) : v.toFixed(1);
function shareText() {
  const pl = B.filter(isP).length, hz = countHZ()[0];
  if (st.res) return `🪐 自分だけの太陽系を作ったよ！ 中心は「${st.star.n}」。${st.res.year}年後、置いた惑星${st.res.placed}個のうち${st.res.left}個が残った。水が液体でいられる帯の中は${st.res.hz}個！`;
  if (pl) return `🪐 自分だけの太陽系を作っているよ！ 中心は「${st.star.n}」、惑星は${pl}個、水が液体でいられる帯の中は${hz}個。100年後に何個残るかな？`;
  return '🪐 星の重さをえらんで、惑星をドラッグで置くと、重力で回りはじめる！ 自分だけの太陽系を作ってみよう。';
}
function dragVel(d) { const r = Math.hypot(d.x0, d.y0), k = 1 / (.15 * periodAt(r)); return [(d.x1 - d.x0) * k, (d.y1 - d.y0) * k]; }
function fx(k, x, y, o) { ev.fx?.(k, x, y, o); }
function sparks(x, y, n, col, sp) { ev.sparks?.(x, y, n, col, sp); }
const bodies = () => B, info = () => ({ GMs, SC, RC_K, R_STAR, ESC_R, dt: nextDt }), undoable = () => hist.length > 0;
export { D, st, STARS, TYPES, KMS, MARK, bodies, info, undoable, isP, zone, defView, rcOf, vescOf, periodAt, vcirc, orbitOf, setStar, add, place, placeCirc, clearAll, resetAll, real, undo, fitR, countHZ, advance, predict, dragVel, colOf, fyr, fau, fme, fbai, shareText, note };
