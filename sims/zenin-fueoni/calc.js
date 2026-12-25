// 全員で増え鬼：計算だけ（3Dとは別）。くわしい式と数字の出どころは、ページの「しくみ」に書いてある
export const WAYS = { walk: { n: '歩く', v: 4 }, run: { n: '走る', v: 8 }, bike: { n: '自転車', v: 15 }, train: { n: '走る＋電車・飛行機', v: 8, rail: 1 } };
export const SET = { see: 20, straight: .5, ship: 25, shipWait: 3, shipMax: 420, train: 60, trainWait: .25, bus: 20, busRho: 1500, shin: 200, shinWait: .5, air: 700, airWait: 2, mt: 5, isPop: 1000, isRho: 50, wLand: 40, wShip: 30, wShipWait: 12, wAir: 850, wAirWait: 4 };   // すべて「めやす」
// 鬼1人が1時間につかまえる人数：つかまえる時間 T(分) ＋ 次の人を見つけるまでの時間
export const rate = (rho, v, T) => 1 / (T / 60 + 1 / (SET.see / 1000 * v * Math.max(rho, .05)));
export const dbl = (n, start = 1) => { let k = 0, x = start; while (x < n) { x *= 2; k++; } return [k, x]; };
const lerp = (a, b, k) => a + (b - a) * k;
// 小さい順に取り出す箱
class Heap { constructor(n) { this.k = new Float32Array(n); this.v = new Int32Array(n); this.n = 0; } push(k, v) { let i = this.n++; if (i >= this.k.length) { const a = new Float32Array(i * 2), b = new Int32Array(i * 2); a.set(this.k); b.set(this.v); this.k = a; this.v = b; } while (i) { const p = i - 1 >> 1; if (this.k[p] <= k) break; this.k[i] = this.k[p]; this.v[i] = this.v[p]; i = p; } this.k[i] = k; this.v[i] = v; } pop() { const r = this.v[0]; this.top = this.k[0]; const k = this.k[--this.n], v = this.v[this.n]; let i = 0; for (; ;) { let c = 2 * i + 1; if (c >= this.n) break; if (c + 1 < this.n && this.k[c + 1] < this.k[c]) c++; if (this.k[c] >= k) break; this.k[i] = this.k[c]; this.v[i] = this.v[c]; i = c; } this.k[i] = k; this.v[i] = v; return r; } }
// 船が上がってよい陸か：来た道をもどって近道をすることはない（鬼が来たことのある、もとの陸へは上がらない）
const voyage = comp => { const from = {}, f = (c, l) => { if (c === l) return false; for (let k = l, n = 0; k > 0 && n < 99; k = from[k], n++) if (k === c) return false; if (from[c] == null) from[c] = l; return true; }; f.from = from; return f; };
export const breathe = () => new Promise(r => setTimeout(r, 0));
const ISLES = [['礼文島', 141.03, 45.37], ['奥尻島', 139.47, 42.15], ['粟島', 139.24, 38.46], ['佐渡島', 138.37, 38.03], ['伊豆大島', 139.39, 34.75], ['八丈島', 139.79, 33.11], ['隠岐', 133.25, 36.22], ['対馬', 129.30, 34.25], ['五島', 128.85, 32.69], ['種子島', 130.99, 30.73], ['奄美大島', 129.45, 28.35], ['与論島', 128.43, 27.05], ['久米島', 126.78, 26.35]];

// ───────── 日本と世界で同じ計算 ─────────
class Field {
  near(x, y, c = 0) { const [u, v] = this.uv(x, y), a = u * this.W - .5, b = v * this.H - .5; let r = -1, m = 1e9; for (let j = Math.max(0, b - 7 | 0); j < Math.min(this.H, b + 8); j++) for (let i = Math.max(0, a - 7 | 0); i < Math.min(this.W, a + 8); i++) { const k = j * this.W + i, q = this.code[k]; if (!q || q > this.mc || (c && q !== c)) continue; const d = (i - a) ** 2 + (j - b) ** 2; if (d < m) { m = d; r = k; } } return r; }
  // すべての計算。{from,me,way,T,hide}
  async run(o, quick) {
    const A = await this.arrive(o.from, o.way, quick), v = WAYS[o.way].v, g = this.P.map(p => rate(p.rho, v, o.T)), n = this.jp.length, t5 = new Float32Array(n), G = new Float32Array(n), w = new Float32Array(n); let mx = 0;
    for (let j = 0; j < n; j++) { const i = this.jp[j], q = g[this.code[i] - 1]; t5[j] = A[i] + Math.log(Math.max(this.pop[i] - 1, 1)) / q; G[j] = q; w[j] = this.pop[i]; if (t5[j] > mx) mx = t5[j]; }
    const left = t => { let s = 0; for (let j = 0; j < n; j++) { const x = G[j] * (t - t5[j]); s += x > 40 ? 0 : x < -40 ? w[j] : w[j] / (1 + Math.exp(x)); } return s; }; if (!quick) await breathe();
    let a = 0, b = mx + 60 / Math.min(...g) + 5; while (left(b) > 1) b *= 1.3; for (let k = 0; k < 26; k++) { const m = (a + b) / 2; left(m) > 1 ? a = m : b = m; } const last = b, tot = this.total, find = f => { let a = 0, b = last; for (let k = 0; k < 22; k++) { const m = (a + b) / 2; 1 - left(m) / tot < f ? a = m : b = m; } return b; }; if (!quick) await breathe();
    const R = { o, A, g, t5, G, w, last, left, half: find(.5), t99: find(.99), t1: find(.01), caught: t => Math.max(1, tot - left(t)) }; if (!quick) await breathe(); R.me = this.mine(R, o); return R;
  }
  // 自分がつかまる時間（50%の時刻と、10%〜90%のはば）
  mine(R, o) { const p = this.P[o.me - 1], v = WAYS[o.way].v; let g, n, A, pos, place; if (o.hide === 'mount') { const i = this.near(...p.mt, o.me); A = R.A[i]; g = rate(SET.mt, v * .5, o.T); n = 30; pos = p.mt; place = p.name + 'の山のおく'; } else if (o.hide === 'isle') { const q = this.isl[o.me - 1], i = this.near(q[1], q[2]); A = R.A[i]; g = rate(SET.isRho, v, o.T); n = SET.isPop; pos = [q[1], q[2]]; place = q[0]; } else { const i = this.near(...p.city, o.me); A = R.A[i]; g = R.g[o.me - 1]; n = Math.max(this.pop[i], 2); pos = p.city; place = p.name + 'の町'; } const L = Math.log(Math.max(n - 1, 1)), t = A + L / g; return { t, lo: Math.max(A, t - 2.197 / g), hi: t + 2.197 / g, A, g, n, pos, place, f: x => 1 / (1 + Math.exp(-g * (x - t))) }; }
}
// ───────── 日本 ─────────
export class Japan extends Field {
  constructor(D, img) {   // D=data.js  img=grid.webp の画素
    super(); this.mc = 47; Object.assign(this, { D, W: D.GW, H: D.GH }); const N = this.N = D.GW * D.GH; this.code = new Uint8Array(N); this.pop = new Float32Array(N); this.ru = new Float32Array(N); const sum = new Float64Array(51);
    for (let i = 0; i < N; i++) { const c = Math.round(img[i * 4] / 5); this.code[i] = c; this.pop[i] = c && c < 48 ? Math.pow(10, img[i * 4 + 1] / 255 * 7) - 1 : 0; this.ru[i] = img[i * 4 + 2] / 248; sum[c] += this.pop[i]; }
    this.P = D.pref.map((p, i) => ({ i: i + 1, name: p[0], pop: p[1] * 1000, area: p[2], rho: p[1] * 1000 / p[2], city: [p[3], p[4]], mt: [p[5], p[6]] })); for (let i = 0; i < N; i++) { const c = this.code[i]; if (c && c < 48) this.pop[i] *= this.P[c - 1].pop / sum[c]; }   // 県の合計を、総務省の値にぴったり合わせる
    this.total = this.P.reduce((a, p) => a + p.pop, 0); this.kw = new Float32Array(this.H); for (let y = 0; y < this.H; y++) this.kw[y] = (D.lon1 - D.lon0) / this.W * 111.32 * Math.cos(this.ll(0, y + .5)[1] * Math.PI / 180);
    this.jp = []; for (let i = 0; i < N; i++) if (this.code[i] && this.code[i] < 48) this.jp.push(i);
    this.road = new Uint8Array(N); this.rails = []; D.rail.forEach(([k, a], li) => { const st = []; for (let j = 0; j < a.length; j += 2) { st.push(this.near(a[j], a[j + 1])); if (j) { const n = Math.ceil(Math.hypot(a[j] - a[j - 2], a[j + 1] - a[j - 1]) * 40); for (let m = 0; m <= n; m++) { const [u, v] = this.uv(lerp(a[j - 2], a[j], m / n), lerp(a[j - 1], a[j + 1], m / n)), c = (v * this.H | 0) * this.W + (u * this.W | 0); this.road[c] = Math.max(this.road[c], 1); if (this.walkSea(lerp(a[j - 2], a[j], m / n), lerp(a[j - 1], a[j + 1], m / n))) this.road[c] = 2; else if (!this.code[c] && this.road[c] < 2) this.road[c] = 3; } } } this.rails.push([k, st]); });
    // 歩いて行ける、ひとつづきの陸に番号をつける（船は、番号のちがう陸へ行くときだけ使う）
    const cp = this.comp = new Uint16Array(N); let id = 0; for (const s of this.jp) { if (cp[s]) continue; cp[s] = ++id; const st = [s]; while (st.length) { const i = st.pop(), x = i % this.W, y = i / this.W | 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { if (x + a < 0 || x + a >= this.W || y + b < 0 || y + b >= this.H) continue; const k = i + b * this.W + a; if (!cp[k] && (this.code[k] && this.code[k] < 48 || this.road[k] === 2)) { cp[k] = id; st.push(k); } } } }
    this.isl = this.P.map(p => { let b = 1e9, r; for (const q of ISLES) { const d = Math.hypot((q[1] - p.city[0]) * .82, q[2] - p.city[1]); if (d < b) { b = d; r = q; } } return r; });
  }
  walkSea(x, y) { return x > 130.85 && x < 131.02 && y > 33.86 && y < 34.03 || x > 132.95 && x < 133.25 && y > 34.03 && y < 34.45; }   // 歩いて海をわたれる所（関門トンネルの人道・しまなみ海道）
  uv(x, y) { const D = this.D; return [(x - D.lon0) / (D.lon1 - D.lon0), (D.y0 - Math.asinh(Math.tan(y * Math.PI / 180))) / (D.y0 - D.y1)]; }
  ll(i, j) { const D = this.D; return [lerp(D.lon0, D.lon1, i / this.W), Math.atan(Math.sinh(lerp(D.y0, D.y1, j / this.H))) * 180 / Math.PI]; }
  // 鬼がいつ着くか。from=県の番号 way=移動のしかた
  async arrive(from, way, quick) {
    const { W, H, N, code, road, ru, kw } = this, v = WAYS[way].v * SET.straight, rail = !!WAYS[way].rail, A = new Float32Array(N + this.D.rail.reduce((a, r) => a + r[1].length / 2, 0)).fill(Infinity), hp = new Heap(1 << 16), off = []; let o = N; for (const [, s] of this.rails) { off.push(o); o += s.length; }
    const at = new Map(), who = []; this.rails.forEach(([k, s], l) => s.forEach((c, j) => { (at.get(c) || at.set(c, []).get(c)).push([l, j]); who[off[l] + j] = [l, j]; })); const air = new Map(), X = {}; if (rail) { for (const k in this.D.air) X[k] = this.near(...this.D.air[k]); for (const [a, b] of this.D.fly) { const p = this.D.air[a], q = this.D.air[b], d = Math.hypot((p[0] - q[0]) * 91, (p[1] - q[1]) * 111), t = SET.airWait + d / SET.air; for (const [m, n] of [[a, b], [b, a]]) (air.get(X[m]) || air.set(X[m], []).get(X[m])).push([X[n], t]); } }
    const s0 = this.near(...this.P[from - 1].city, from); this.s0 = s0; A[s0] = 0; hp.push(0, s0); const step = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.414], [1, -1, 1.414], [-1, 1, 1.414], [-1, -1, 1.414]], ok = k => code[k] > 0 && code[k] < 48 || road[k] === 2, relax = (n, t) => { if (t < A[n]) { A[n] = t; hp.push(t, n); } }; const sd = new Float32Array(N), lab = new Uint16Array(N), land1 = voyage(this.comp); land1.from[this.comp[s0]] = -1; let cnt = 0;
    while (hp.n) {
      const i = hp.pop(), t = hp.top; if (t > A[i]) continue; if (!quick && ++cnt % 24000 === 0) await breathe();
      if (i >= N) { const [l, j] = who[i], [k, s] = this.rails[l], sp = k === 's' ? SET.shin : k === 'l' ? SET.train : 40; relax(s[j], t + .05); for (const d of [-1, 1]) if (s[j + d] != null) { const a = s[j], b = s[j + d]; relax(i + d, t + Math.hypot(a % W - b % W, (a / W | 0) - (b / W | 0)) * kw[a / W | 0] / sp); } continue; }
      if (code[i] === 50) continue; const x = i % W, y = i / W | 0, land = ok(i);
      if (rail && land) { const L = at.get(i); if (L) for (const [l, j] of L) relax(off[l] + j, t + (this.rails[l][0] === 's' ? SET.shinWait : SET.trainWait)); const F = air.get(i); if (F) for (const [n, d] of F) relax(n, t + d); }
      for (const [dx, dy, d] of step) { const a = x + dx, b = y + dy; if (a < 0 || b < 0 || a >= W || b >= H) continue; const n = b * W + a; if (code[n] === 50) continue; const ln = ok(n), km = d * kw[y]; if (ln && land) relax(n, t + km / (rail && this.pop[n] > SET.busRho * kw[y] * kw[y] * 1.1 ? SET.bus : v * (road[n] ? 1 : .62 / (1 + 2.6 * ru[n])))); else if (ln) { if (land1(this.comp[n], lab[i])) relax(n, t + km / SET.ship + .2); } else { const q = land ? km : sd[i] + km, w = t + km / SET.ship + (land ? SET.shipWait : 0); if (q < SET.shipMax && (w < A[n] || q < sd[n] * .8 - 12)) { sd[n] = q; lab[n] = land ? this.comp[i] : lab[i]; A[n] = w; hp.push(w, n); } } }
    }
    return A;
  }
}
// ───────── 世界（1度のます目） ─────────
const WIS = [['ハワイ', -155.5, 19.6], ['フィジー', 178, -17.8], ['モーリシャス', 57.5, -20.2], ['アイスランド', -21.9, 64.1], ['バルバドス', -59.6, 13.1], ['マルタ', 14.4, 35.9]];
const gc = (a, b) => { const D = Math.PI / 180, s = Math.sin((b[1] - a[1]) * D / 2) ** 2 + Math.cos(a[1] * D) * Math.cos(b[1] * D) * Math.sin((b[0] - a[0]) * D / 2) ** 2; return 12742 * Math.asin(Math.sqrt(Math.min(1, s))); };
export class World extends Field {
  constructor(D, img) {
    super(); this.mc = 249; Object.assign(this, { D, W: D.GW, H: D.GH }); const N = this.N = D.GW * D.GH; this.code = new Uint8Array(N); this.pop = new Float32Array(N); this.ru = new Float32Array(N); const sum = new Float64Array(256), s0 = D.reg.reduce((a, r) => a + r[1], 0);
    for (let i = 0; i < N; i++) { const c = this.code[i] = img[i * 4]; this.pop[i] = c && c < 250 ? Math.pow(10, img[i * 4 + 1] / 255 * 9) - 1 : 0; this.ru[i] = img[i * 4 + 2] / 252 * 5; sum[c] += this.pop[i]; }
    this.P = D.reg.map((p, i) => ({ i: i + 1, name: p[0], pop: p[1] / s0 * D.total * 1000, rho: p[2], city: [p[3], p[4]], land: !!p[5] })); for (let i = 0; i < N; i++) { const c = this.code[i]; if (c && c < 250 && sum[c]) this.pop[i] *= this.P[c - 1].pop / sum[c]; }
    this.jp = []; for (let i = 0; i < N; i++) if (this.code[i] && this.code[i] < 250) this.jp.push(i); this.total = D.total * 1000; { let q = 0; for (const i of this.jp) q += this.pop[i]; for (const i of this.jp) this.pop[i] *= this.total / q; }
    const cp = this.comp = new Uint16Array(N); let id = 0; for (const s of this.jp) { if (cp[s]) continue; cp[s] = ++id; const st = [s]; while (st.length) { const i = st.pop(), x = i % this.W, y = i / this.W | 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { if (y + b < 0 || y + b >= this.H) continue; const k = (y + b) * this.W + (x + a + this.W) % this.W; if (!cp[k] && this.code[k] && this.code[k] < 250) { cp[k] = id; st.push(k); } } } }
    for (const p of this.P) { let b = -1e9; p.mt = p.city; for (const i of this.jp) if (this.code[i] === p.i) { const v = this.ru[i] * 1.2 - Math.log10(this.pop[i] + 10); if (v > b) { b = v; p.mt = this.ll(i % this.W + .5, (i / this.W | 0) + .5); } } } this.isl = this.P.map(p => WIS.reduce((a, q) => { const d = gc(p.city, [q[1], q[2]]); return d < a[0] ? [d, q] : a; }, [1e9])[1]);
  }
  uv(x, y) { return [(x + 180) / 360, (90 - y) / 180]; }
  ll(i, j) { return [i / this.W * 360 - 180, 90 - j / this.H * 180]; }
  async arrive(from, way, quick) {
    const { W, H, N, code, ru, comp } = this, fly = !!WAYS[way].rail, v = fly ? SET.wLand : WAYS[way].v * SET.straight, A = new Float32Array(N).fill(Infinity), hp = new Heap(1 << 16), lab = new Uint16Array(N), air = new Map(); if (fly) for (const [a, b] of this.D.fly) { const p = this.D.hub[a], q = this.D.hub[b], m = this.near(...p), n = this.near(...q), t = SET.wAirWait + gc(p, q) / SET.wAir; for (const [i, j] of [[m, n], [n, m]]) (air.get(i) || air.set(i, []).get(i)).push([j, t]); }
    const s0 = this.near(...this.P[from - 1].city, from), ok = k => code[k] > 0 && code[k] < 250, relax = (n, t) => { if (t < A[n]) { A[n] = t; hp.push(t, n); return 1; } }; A[s0] = 0; hp.push(0, s0); const land1 = voyage(comp); land1.from[comp[s0]] = -1; let cnt = 0;
    while (hp.n) { const i = hp.pop(), t = hp.top; if (t > A[i]) continue; if (!quick && ++cnt % 16000 === 0) await breathe(); const x = i % W, y = i / W | 0, land = ok(i), F = land && air.get(i); if (F) for (const [n, d] of F) relax(n, t + d); const cs = Math.cos((90 - y - .5) * Math.PI / 180);
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { if (!dx && !dy || y + dy < 0 || y + dy >= H) continue; const n = (y + dy) * W + (x + dx + W) % W; if (code[n] === 250) continue; const km = Math.hypot(dx * cs, dy) * 111.32, ln = ok(n); if (ln && land) relax(n, t + km / v * (1 + .55 * ru[n])); else if (ln) { if (land1(comp[n], lab[i])) relax(n, t + km / SET.wShip + 1); } else { const w = t + km / SET.wShip + (land ? SET.wShipWait : 0); if (w < A[n]) { lab[n] = land ? comp[i] : lab[i]; relax(n, w); } } } }
    return A;
  }
}
export const fmtT = h => { if (h < 1 / 60) return '0分'; if (h < 1) return Math.round(h * 60) + '分'; if (h < 48) { const m = Math.round(h * 60 / 10) * 10; return h < 10 ? `${m / 60 | 0}時間${m % 60 ? m % 60 + '分' : ''}` : Math.round(h) + '時間'; } const d = Math.floor(h / 24 + 1e-6), r = Math.round(h - d * 24); return h < 240 ? (r === 24 ? `${d + 1}日` : `${d}日${r ? r + '時間' : ''}`) : Math.round(h / 24) + '日'; };
export const fmtN = n => { n = Math.max(0, n); if (n < 1e4) return Math.round(n).toLocaleString('ja-JP') + '人'; if (n < 1e8) { const m = n / 1e4; return (m < 100 ? Math.round(m * 10) / 10 : Math.round(m)).toLocaleString('ja-JP') + '万人'; } const o = Math.floor(n / 1e8), m = Math.round((n - o * 1e8) / 1e4); return `${o}億${m ? m.toLocaleString('ja-JP') + '万' : ''}人`; };
