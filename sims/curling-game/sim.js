// カーリングの計算：一定の摩擦＋回転の向きに曲がる＋同じ重さの円どうしの衝突。x=右、y=ハウスへ（手前のホッグラインが0）。元のページの計算を、そのまま移したもの
const K = {"G": 9.80665, "LEN": 45.72, "W": 4.75, "TT": 34.747, "HH": 21.946, "HOGT": 6.401, "BACKT": 1.829, "HACKT": 3.658, "R12": 1.829, "R8": 1.219, "R4": 0.61, "RB": 0.152, "CIRC": 0.914, "HMIN": 0.114, "M": 19.96, "MMIN": 17.24, "MU": 0.01, "MULO": 0.006, "MUHI": 0.016, "SWF": 0.92, "CURL": 0.078, "SWC": 0.7, "E": 1.0, "W0": 1.3, "ERR": [-0.03, 0.01], "CPU": [{"sv": 0.035, "sa": 0.3}, {"sv": 0.018, "sa": 0.14}, {"sv": 0.007, "sa": 0.05}], "R": 0.14546761798599234, "TEE": 28.347, "HOGF": 21.946, "BACK": 30.176000000000002, "VTEE": 2.3579, "VDEF": 2.36, "AIMDEF": -1.11};
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const G = K.G, R = K.R, W = K.W, HW = W / 2, TEE = K.TEE, BACK = K.BACK, HOGF = K.HOGF, MU = K.MU, DT = 1 / 60;
const NEARHOUSE = -K.HOGT, YMIN = -K.HOGT - (K.LEN - K.TT) / 2, YMAX = TEE + (K.LEN - K.TT) / 2;
const TEAM = ['あなた', 'CPU'], COL = ['#ef4444', '#facc15'], COLD = ['#991b1b', '#a16207'], TN = ['赤', '黄'];

// ---------- 物理（一定の摩擦でおそくなる＋回転の向きに曲がる＋同じ重さの円どうしの衝突） ----------
const stopDist = (v, mu) => v * v / (2 * (mu || MU) * G);
let SID = 0;
const mkStone = (team, x, y) => ({ id: ++SID, team, x, y, vx: 0, vy: 0, spin: 0, ang: Math.random() * 6.28, on: true, mv: false, hit: false, shooter: false, path: 0, swept: 0, T: 0, v0: 0, out: null });
function launch(stones, team, v, aim, spin) {
  const th = Math.atan2(aim, TEE), s = mkStone(team, 0, 0);
  for (const o of stones) o.shooter = false;
  s.vx = v * Math.sin(th); s.vy = v * Math.cos(th); s.spin = spin; s.mv = true; s.shooter = true; s.v0 = v; s.ang = 0;
  stones.push(s); return s;
}
// 1コマ（dt秒）進める。sweep＝投げたストーンをこすっているか。ev に「ぶつかった」「外に出た」を入れる。動いている石があれば true
function stepWorld(stones, dt, sweep, ev) {
  let moving = false;
  for (const s of stones) {
    if (!s.on || !s.mv) continue;
    const v = Math.hypot(s.vx, s.vy), sw = !!sweep && s.shooter, mu = MU * (sw ? K.SWF : 1), dv = mu * G * dt;
    if (v <= dv) {
      const d = v * v / (2 * mu * G), u = v || 1;
      s.x += s.vx / u * d; s.y += s.vy / u * d; s.path += d; s.T += v / (mu * G); if (sw) s.swept += d;
      s.vx = s.vy = 0; s.mv = false; s.spin = 0;
    } else {
      const v2 = v - dv, d = (v + v2) / 2 * dt; let ph = Math.atan2(s.vx, s.vy);
      const dph = s.spin ? s.spin * K.CURL * (sw ? K.SWC : 1) * Math.log(v / v2) : 0, pm = ph + dph / 2;
      s.x += Math.sin(pm) * d; s.y += Math.cos(pm) * d; ph += dph; s.vx = v2 * Math.sin(ph); s.vy = v2 * Math.cos(ph);
      s.path += d; s.T += dt; if (sw) s.swept += d; s.ang += s.spin * K.W0 * dt; moving = true;
    }
  }
  const n = stones.length;
  for (let i = 0; i < n; i++) {
    const a = stones[i]; if (!a.on) continue;
    for (let j = i + 1; j < n; j++) {
      const b = stones[j]; if (!b.on || (!a.mv && !b.mv)) continue;
      const dx = b.x - a.x, dy = b.y - a.y, d2 = dx * dx + dy * dy; if (d2 >= 4 * R * R) continue;
      const d = Math.sqrt(d2) || 1e-9, nx = dx / d, ny = dy / d, vn = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny;
      if (vn > 0) {
        const jn = (1 + K.E) / 2 * vn;
        a.vx -= jn * nx; a.vy -= jn * ny; b.vx += jn * nx; b.vy += jn * ny;
        a.mv = b.mv = true; a.hit = b.hit = true; moving = true;
        if (ev) ev.push({ type: 'hit', x: a.x + nx * R, y: a.y + ny * R, vn, a, b });
      }
      const ov = (2 * R - d) / 2; a.x -= nx * ov; a.y -= ny * ov; b.x += nx * ov; b.y += ny * ov;
    }
  }
  for (const s of stones) {
    if (!s.on) continue;
    if (Math.abs(s.x) + R >= HW) { s.on = false; s.mv = false; s.out = 'side'; if (ev) ev.push({ type: 'out', s }); }
    else if (s.y - R > BACK) { s.on = false; s.mv = false; s.out = 'back'; if (ev) ev.push({ type: 'out', s }); }
  }
  return moving;
}
// 全部止まったあと：ホッグラインをこえなかった（ほかの石に当たっていない）投げた石を取りのぞく
function settle(stones, ev) {
  for (const s of stones) if (s.on && s.shooter && !s.hit && s.y - R <= HOGF) { s.on = false; s.out = 'hog'; if (ev) ev.push({ type: 'out', s }); }
}
const cloneStones = a => a.filter(s => s.on).map(s => Object.assign({}, s, { mv: false, vx: 0, vy: 0, shooter: false }));
// その場で最後まで計算する（画面は変えない）。shot: {v, aim, spin, sweep(true/false)}
function simulate(stones0, team, shot, keepPts) {
  const stones = cloneStones(stones0), s = launch(stones, team, shot.v, shot.aim || 0, shot.spin == null ? 1 : shot.spin), ev = [], pts = keepPts ? [[0, 0]] : null;
  let n = 0, firstHit = null;
  while (n++ < 9000) {
    const mv = stepWorld(stones, DT, !!shot.sweep, ev);
    if (pts && s.on && n % 4 === 0) pts.push([s.x, s.y]);
    if (!firstHit) { const h = ev.find(e => e.type === 'hit' && (e.a === s || e.b === s)); if (h) firstHit = { vn: h.vn, other: h.a === s ? h.b : h.a, path: s.path }; }
    if (!mv) break;
  }
  settle(stones, ev); if (pts && s.on) pts.push([s.x, s.y]);
  return { stones, shooter: s, ev, firstHit, pts };
}
const distTee = s => Math.hypot(s.x, s.y - TEE);
// 得点：ハウスの中（または円にふれている）石のうち、中心にいちばん近いチームだけ。相手のいちばん近い石より内がわの数
function scoreOf(stones) {
  const all = stones.filter(s => s.on).map(s => ({ s, d: distTee(s) })).filter(o => o.d <= K.R12 + R + 1e-9).sort((a, b) => a.d - b.d);
  if (!all.length) return { team: -1, pts: 0, list: [], all };
  const t = all[0].s.team; let n = 0; for (const o of all) { if (o.s.team === t) n++; else break; }
  return { team: t, pts: n, list: all.slice(0, n), all };
}

// ---------- ねらいの計算（お手本・CPU用） ----------
// (tx,ty) に止まる速さとねらう場所をさがす（スイープなし・ほかの石に当たらない場合）
function solveStop(tx, ty, spin) {
  let v = Math.sqrt(2 * MU * G * Math.hypot(tx, ty)), aim = tx * TEE / ty;
  for (let i = 0; i < 14; i++) {
    const r = simulate([], 0, { v, aim, spin }).shooter, ex = tx - r.x, ey = ty - r.y;
    if (Math.abs(ex) < 0.002 && Math.abs(ey) < 0.002) break;
    aim += ex * TEE / ty; v = Math.sqrt(Math.max(0.5, v * v + 2 * MU * G * ey));
  }
  return { v, aim, spin };
}
// 石 target に、できるだけ真正面から当たるねらう場所をさがす
function solveHit(stones, target, v, spin) {
  let best = null;
  const tryAim = aim => { const r = simulate(stones, 0, { v, aim, spin }); if (r.firstHit && r.firstHit.other.id === target.id) { const q = r.firstHit.vn; if (!best || q > best.q) best = { v, aim, spin, q }; } };
  for (let a = -2; a <= 2.0001; a += 0.04) tryAim(a);
  if (best) { const c = best.aim; for (let a = c - 0.04; a <= c + 0.0401; a += 0.004) tryAim(a); }
  return best;
}
function gauss() { let u = 0, v = 0; while (!u) u = Math.random(); v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.283185307 * v); }
function evalFor(team, stones, last) {
  const sc = scoreOf(stones); let val = sc.team < 0 ? 0 : (sc.team === team ? 1 : -1) * sc.pts * 100, own = 9, opp = 9;
  for (const s of stones) { if (!s.on) continue; const d = distTee(s); if (s.team === team) { own = Math.min(own, d); if (!last && s.y < TEE - K.R12 - R && s.y > TEE - 5 && Math.abs(s.x) < 1) val += 4; } else opp = Math.min(opp, d); }
  return val + (Math.min(opp, 4) - Math.min(own, 4)) * 6;
}
// CPU：速さ・ねらう場所・回転をたくさんためして、いちばんよい結果になる投げ方をえらぶ（ゲーム用の設定）
// 少しずつ計算する（画面が止まらないように、1コマにつき数ミリ秒だけ進める）
function planJob(team, stones, last) {
  const list = [], vs = [];
  for (let v = 2.1; v <= 2.5001; v += 0.025) vs.push(v);
  vs.push(2.9, 3.3, 3.8);
  for (const spin of [1, -1]) for (const v of vs) for (let aim = -1.9; aim <= 1.9001; aim += 0.1) list.push({ v, aim, spin });
  return { team, stones: cloneStones(stones), last, list, i: 0, best: null };
}
function planRun(job, ms) {
  const t0 = performance.now();
  while (job.i < job.list.length) {
    const q = job.list[job.i++], r = simulate(job.stones, job.team, q), val = evalFor(job.team, r.stones, job.last) - (q.v > 2.6 ? 1 : 0);
    if (!job.best || val > job.best.val) job.best = { v: q.v, aim: q.aim, spin: q.spin, val, hit: !!r.firstHit, L: r.shooter.path };
    if (ms != null && (job.i & 7) === 0 && performance.now() - t0 > ms) return null;
  }
  return job.best;
}
function cpuPlan(team, stones, last) { return planRun(planJob(team, stones, last)); }
export { K, G, R, W, HW, TEE, BACK, HOGF, MU, DT, NEARHOUSE, YMIN, YMAX, TEAM, COL, COLD, TN, clamp, stopDist, mkStone, launch, stepWorld, settle, cloneStones, simulate, distTee, scoreOf, solveStop, solveHit, gauss, planJob, planRun, cpuPlan };
