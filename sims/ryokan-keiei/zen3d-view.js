// お膳の3D：本体（2026-12-27 担当K）
// 合言葉「満室なのに、残らない。」──費用の皿が1皿ずつ下げられて、最後に残ったひと皿が、もうけ。
//   const z = new ZenView(el); z.set({ month, dishes:[{k,p},…], left }); await z.serve(); await z.take('tesuryo'); await z.last(); z.focus('all'|k|'last')
import { View, THREE, V4, DEAD, nap } from './choba3d-core.js';
import { TexSet, TexOne, Env, LightBake, dome } from './choba3d-bake.js';
import { Z, ZN, G_FOOD, G_WARE, G_MAKIE, SKY_ZEN } from './zen3d-tex.js';
import { mats, ND, YT } from './zen3d-gl.js';
import { ID, FP, OKI, foodGeo, okiGeo, zenGeo } from './zen3d-food.js';
import { Geo, clamp, lerp, smooth, min, max, abs, sin, cos, sqrt, hypot, PI, pow } from './choba3d-geo.js';
const lin = c => [c >> 16 & 255, c >> 8 & 255, c & 255].map(v => v / 255), SEA = m => m >= 3 && m <= 5 ? 0 : m >= 6 && m <= 8 ? 1 : m >= 9 && m <= 11 ? 2 : 3;
// 費用の名前 → 皿の番号
const KD = { tesuryo: [1], jinken: [2, 3, 4], shokuzai: [5], konetsu: [6], shiki: [7, OKI], shuzen: [8], koukoku: [9], zei: [10], hensai: [11], sonota: [12] }, DK = {}; for (const k in KD) for (const i of KD[k]) DK[i] = k;
const PB = { tesuryo: .13, jinken: .33, shokuzai: .20, konetsu: .10, shiki: .05, shuzen: .04, koukoku: .02, zei: .04, hensai: .06, sonota: .02 }, HOT = { 2: 1, 3: 1, 4: .7, 6: .8, 5: .5, 11: .5, 8: .3 };
// ならべ方：横長と縦長。[x, z]
const LAY = [
  { hw: 3.30, hd: 2.20, mk: 2.20, p: { 1: [-1.86, -1.50], 11: [.36, -1.36], 5: [1.84, -1.30], 6: [2.86, -1.62], 9: [-2.02, -.46], 10: [-.36, -.42], 8: [.92, -.02], 12: [2.38, -.20], 2: [-2.56, .84], 3: [1.02, 1.17], 4: [2.36, .96], 7: [2.44, 1.80], 13: [-.62, 1.84], 18: [-1.62, 1.84], L: [-.90, .74] } },
  { hw: 2.48, hd: 3.08, mk: 1.72, p: { 1: [-.80, -2.34], 11: [1.45, -2.12], 9: [-1.14, -1.34], 5: [1.50, -.60], 6: [-1.92, -.52], 10: [-1.00, -.44], 12: [.12, -.50], 8: [-1.52, .60], 4: [-.12, .66], L: [1.42, .80], 2: [-1.62, 1.86], 3: [1.62, 1.86], 7: [.0, 1.72], 13: [.16, 2.68], 18: [-.84, 2.68] } }];
// 器の色：春夏秋冬
const PAL = { 1: [0xd3d6be, 0xdfe7e6, 0x99683f, 0x66727e], 2: [0xf0dad8, 0xa6cbc6, 0x45634b, 0x34507e], 3: [0xf1f2ea, 0xbfe0dc, 0xe9dfc8, 0xe9eff3], 4: [0xddd3bf, 0xdfe8e4, 0x7a533a, 0x46444a], 5: [0xf5e2e2, 0xb1d3cd, 0xd29a58, 0x36568f], 7: [0xf2bfcb, 0x86c0b8, 0xdf9242, 0xf5f7f6], 8: [0x8c2313, 0x8c2313, 0x8c2313, 0x8c2313], 9: [0xf4f3ec, 0xf0f5f4, 0xf3efe4, 0xf2f5f7] };
const SUN = [[1.0, .955, .925], [.965, 1.0, .985], [1.0, .915, .81], [.90, .965, 1.06]];
const lastKind = v => !(v >= 0) ? 0 : v >= .15 ? ID.tai : v >= .08 ? ID.yaki : v >= .03 ? ID.koba : ID.tsuke, LAST = [ID.tai, ID.yaki, ID.koba, ID.tsuke], ez = t => t * t * (3 - 2 * t);

export class ZenView extends View {
  constructor(el) {
    super(el, { name: 'ZEN3D', bg: '#120b09', label: '月のしめのお膳。費用の皿が1皿ずつ下げられ、最後に残ったひと皿が、もうけ' });
    this.o = { month: 11, dishes: Object.keys(PB).map(k => ({ k, p: PB[k] })), left: .01 }; this.di = Array.from({ length: ND }, (_, i) => ({ i, on: 0, m: 0, t: 0, dl: 0, s: 1, a: 1, x: 0, z: 0, y: 0, f: 0, st: 0, dx: 0, tx: 0, ty: 0, rg: 0, fg: 0 })); this.f0 = 'all'; this.cur = null; this.ly = 0; this.tray = { on: 1, y: 0, m: 0, t: 0, x: 0, z: 0, f: 1 }; this.fi = 1; this.mark = 0; this.sea = -1; this.bk0 = 0;
    this._place(1); if (this.ok) this.ready = this._boot().catch(e => { if (e !== DEAD) { console.error(e); this.ok = false; this.host.style.display = 'none'; } return this; });
  }
  /* ── 作る ── */
  async _boot() {
    const t0 = performance.now(), T = this.tm = {}, mk = k => { T[k] = Math.round(performance.now() - t0); }, U = this.U, L = this.lite; await nap(0); this.mats = mats(this); const S = this.C, M = this.mats; if (this.dead) throw DEAD; if (L) this.rf = false; this.rfA = 30; this.alt = 1;
    U.uTn.value.set(1.0, .22, 1.02, .55); U.uGr.value.set(.012, .008, .010, 0); U.uSQ.value.set(.085, .014, .92, .0012); U.uRQ.value.set(1, 1, 0, 0);
    FP.forEach((f, i) => S.uFt.value[i].set(f[0], f[1], f[2], f[3])); S.uFt.value[OKI].set(0, .075, .16, .08);
    this.ts = new TexSet(this, L ? 256 : 512, ZN); const a = this.ts.split(G_FOOD, [[0, 1, 2], [3, 7], [4, 5], [6]]), b = this.ts.split(G_WARE, [[1, 2, 0], [3, 5, 6], [4, 7, 12], [8, 10], [9, 11]]); this.mk = new TexOne(this, L ? 1024 : 1536, L ? 640 : 960, G_MAKIE); this.env = new Env(this, SKY_ZEN, L ? 48 : 112); this.lb = new LightBake(this, { size: L ? 1024 : 2048 }); await this._br();
    const c1 = this._pre([M.zen, M.food, M.foodR, M.tat, ...this.ts.mats, ...this.mk.mats, ...this.env.mats, ...this.lb.mats, ...Object.values(this.pm), ...Object.values(M)].filter((m, i, A) => A.indexOf(m) === i));
    // 形
    const G = new Geo(260000); G.co = 1; await this._run(foodGeo(G, L), 'geo'); okiGeo(G); await this._br(); const og = this.oG = G.build(); this.I0 = await this._run(this._sort(og, og.index.array), 'sort'); this.J0 = await this._run(this._sort(og, og.lo.index.array), 'sort'); await this._br(); const add = (g, m, ly = 0, s = this.sc) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.matrixAutoUpdate = false; if (ly) o.layers.enable(1); s.add(o); return o; };
    this.food = add(og, [M.food, M.foodR]); this.food.renderOrder = -1; this.foodR = add(og.lo, [M.foodR]); this.foodR.layers.set(1); this.zen = LAY.map(l => add(zenGeo(l.hw * 2, l.hd * 2).build(), M.zen)); { const g = new THREE.PlaneGeometry(34, 30); g.rotateX(-PI / 2); g.translate(0, YT, -4); g.boundingSphere = og.boundingSphere; this.tat = add(g, M.tat); this.tat.renderOrder = 5; } this.shf = add(og.lo, [M.shf], 0, this.ss); this.shz = this.zen.map(z => add(z.geometry, M.shz, 0, this.ss));
    const quad = (E, F) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aE', new THREE.InstancedBufferAttribute(new Float32Array(E.flat()), 4)); g.setAttribute('aF', new THREE.InstancedBufferAttribute(new Float32Array(F.flat()), 4)); g.instanceCount = E.length; g.boundingSphere = og.boundingSphere; return g; };
    this.yu = add(quad([[2, 0, .66, 0], [3, 0, .44, 0], [4, 0, .34, 0], [5, 0, .88, 0], [5, .1, .92, .2], [6, 0, .54, 0], [11, 0, .62, 0], [11, -.2, .60, .1], [14, 0, .2, 0], [15, 0, .1, 0]], [[.42, 1.15, .1, .48], [.40, 1.15, .27, .85], [.38, .95, .42, .42], [.55, 1.55, .55, 1.0], [.42, 1.2, .71, .7], [.26, .85, .83, .62], [.52, 1.35, .37, .80], [.40, 1.0, .93, .55], [.8, 1.1, .61, .5], [.5, .9, .17, .55]]), M.yu, 0, this.so); this.hi = add(quad([[5, 0, .085, .285], [11, 0, .085, .3135]], [[.125, .30, .2, 1], [.125, .29, .7, 1]]), M.hi, 0, this.so); mk('形');
    await c1; mk('組み立て');
    // 模様
    await this._run(this.ts.paint([[Z.flat, b[0], 0, 0], [Z.maguro, a[0], 0, .006], [Z.salmon, a[1], 1, .006], [Z.tai, a[2], 2, .005], [Z.koromo, a[3], 3, .020], [Z.beef, a[4], 4, .012], [Z.skin, a[5], 5, .012], [Z.custard, a[7], 7, .004], [Z.ichigo, a[6], 6, .016], [Z.glaze, b[1], 1, .006], [Z.lacq, b[2], 2, .003], [Z.iron, b[3], 3, .012], [Z.wood, b[4], 4, .008], [Z.towel, b[5], 5, .020], [Z.washi, b[6], 6, .010], [Z.igusa, b[7], 7, .012], [Z.leaf, b[8], 8, .012], [Z.take, b[9], 9, .030], [Z.ai, b[10], 10, .003], [Z.yaki, b[11], 11, .012], [Z.clay, b[12], 12, .010]]), 'ts'); this.ts.mips(); U.uT.value = this.ts.a.texture; U.uNr.value = this.ts.n.texture; await this._br(); await this._run(this.env.bake(), 'env'); U.uEnv.value = this.env.t.texture; this.sea = SEA(this.o.month); await this._run(this.mk.paint(this.sea, .004), 'mk'); S.uMa.value = this.mk.a.texture; S.uMn.value = this.mk.n.texture; mk('模様');
    // 光を焼く：皿ごとに、ほかの皿とは別に
    const P = og.attributes.position.array, I = og.attributes.aI.array, hi = Array(ND).fill(.1), rd = Array(ND).fill(.05); for (let i = 0; i < og.nv; i++) { const k = I[i * 4]; hi[k] = max(hi[k], P[i * 3 + 1]); } for (let i = 0; i < og.nv; i++) { const k = I[i * 4], j = i * 3; rd[k] = max(rd[k], hypot(P[j], P[j + 1] - hi[k] / 2, P[j + 2])); if ((i & 65535) === 65535) await this._br(); } const tiles = hi.map((h, i) => [0, h / 2, 0, rd[i] * 1.03]); this.bk = await this._run(this.lb.vert(og, this._lamps(L), { tiles, bias: .006, rad: .010 }), 'lb'); U.uVL.value = this.bk.a; U.uVS.value = this.bk.b; mk('光');
    await this._idle(); mk('光の待ち'); let a0 = 0; for (const k of ['lb', 'ts', 'env']) { a0 = performance.now(); this[k].done(); this._blk(a0, 'done-' + k); await this._br(); } a0 = performance.now(); this._apply(); this._size(1); this.cur = null; this._cam(0, 1); this._write(); this._light(); this._sun(); this._blk(a0, 'set'); og.groups.push({ start: 0, count: 3, materialIndex: 1 }); await this._warm(this.ss, this.lc, this.shT); await this._warm(this.sc, this.cam, this.rtC); this._grp(); await this._warm(this.so, this.cam, this.rtF || this.rtC); await this._warmPost(); this.booted = true; this.T1 = performance.now(); if (this.go) this._wake(1); else this.frame(0); mk('できた'); return this;
  }
  // 光の置き場所：0 部屋のうす明かり 1 障子 2 行灯と手前の灯り 3 固形燃料の火。0〜2 は、上を向いた面で 1 になるようにそろえる
  _lamps(L) {
    const s = [], nz = (g, A) => { let n = 0; for (const [d, w] of A) n += w * max(0, d[1] / hypot(...d)); for (const [d, w] of A) s.push({ g, w: w / n, d }); };
    nz(0, dome(L ? 14 : 44, -.10).map(d => [d, .55 + .45 * d[1]])); const W = []; for (let i = 0, n = L ? 3 : 5; i < n; i++) for (let j = 0, m = L ? 2 : 3; j < m; j++) W.push([[-1.42 + 1.36 * (i + .5) / n, .20 + 1.08 * (j + .5) / m, -1], 1]); for (const [a, b] of L ? [[0, .7]] : [[-.3, .5], [.3, .5], [-.3, 1.0], [.3, 1.0]]) W.push([[-1, b, a], .42]); nz(1, W);
    nz(2, [[[.88, .30, -.46], .28], [[.86, .42, -.50], .22], ...(L ? [[[.15, 1.25, 1], 1.4]] : [[-.45, 1.0], [.1, .8], [.7, 1.0], [-.2, 1.5], [.5, 1.6], [.15, 2.2]].map(([a, b]) => [[a, b, 1], .24])), [[.25, 1.5, .8], .5], [[.0, 1.5, .5], .4]]); for (const a of [[0, 1, 0], [0, .1, 1], [.8, .3, -.5], [-.8, .3, -.5]]) s.push({ g: 3, w: a[1] === 1 ? .16 : .07, p: [0, .22, .12], a }); return s;
  }
  /* ── 決まった形をとる関数 ── */
  set(o = {}) { this.sid = (this.sid || 0) + 1; this.o = { ...this.o, bare: false, ...o }; this.f0 = 'all'; this.mark = 0; Object.assign(this.tray, { on: 1, y: 0, m: 0, t: 0, x: 0, z: 0, f: 1 }); this._place(1); this.lw0 = 0; if (this.ok && this.booted) { this._apply(); this._wake(1); } return this; }
  // お膳がととのう（1.2秒）
  async serve() {
    const id = this.sid = (this.sid || 0) + 1; await this.ready; if (id !== this.sid) return; this.o.bare = false; this.f0 = 'all'; this.mark = 0; Object.assign(this.tray, { on: 1, y: 0, m: 0, t: 0, x: 0, z: 0, f: 1 }); this._place(1); if (!this.ok) return nap(1200); if (this.still) { this._apply(); this._wake(1); return nap(500); }
    const O = [13, 18, 7, 1, 11, 9, 5, 6, 10, 8, 12, 2, 4, 3, ...LAST]; let n = 0; const L = O.filter(i => this.di[i].on), W = this.di; for (const i of L) { const w = W[i]; w.m = 1; w.t = 0; w.dl = .80 * n++ / L.length; w.f = 0; w.st = 0; w.dx = 0; } this.fi = 0; this._ix(); this._wake(1); await nap(1230);
  }
  // その皿が持ち上がって、画面の外へ。ぬれた輪だけ残る（0.35秒）
  async take(k) {
    await this.ready; const L = (KD[k] || (k === 'last' ? LAST : [])).filter(i => this.di[i].on); if (!L.length) return nap(20); if (this.f0 !== 'all') { this.f0 = 'all'; } for (const i of L) this._out(i, 0); this._wake(1); await nap(this.ok ? 350 : 350);
  }
  // 残ったひと皿へ寄る。もうけがマイナスなら、はしも、お膳も下げられて、畳だけ
  async last() {
    await this.ready; const id = this.sid; this.f0 = 'last'; if (lastKind(this.o.left)) { this._wake(1); return nap(this.still ? 600 : 1500); }
    this.f0 = 'all'; this._wake(1); await nap(380); if (id !== this.sid) return; for (const i of [13, OKI]) if (this.di[i].on) this._out(i, 0); this._wake(1); await nap(700); if (id !== this.sid) return; const t = this.tray; for (const w of this.di) if (w.on) { this._out(w.i, 0); } if (this.still || !this.ok) { t.on = 0; t.f = 0; this.mark = 1; } else { t.m = 2; t.t = 0; } for (const w of this.di) w.rg = w.fg = 0; this._wake(1); await nap(650); if (id !== this.sid) return; this.f0 = 'none'; this._wake(1); await nap(this.still ? 400 : 1500);
  }
  focus(k = 'all') { this.f0 = k; this._wake(1); return this; }
  flush() { for (const w of this.di) if (w.m) { if (w.m === 2) { w.on = 0; w.f = 0; } else { w.f = 1; w.y = 0; w.st = 1; } w.m = 0; } if (this.tray.m) { this.tray.on = 0; this.tray.m = 0; this.tray.f = 0; this.mark = 1; } this.wr = 1; }
  free() { this.ts?.free(); this.mk?.done(); this.mk?.free(); this.env?.free(); this.bk?.rt.dispose(); }
  /* ── 皿 ── */
  _lay() { return LAY[this.ly]; }
  // 皿の場所・大きさ・ある／ないを決める
  _place(snap) {
    const o = this.o, P = this._lay().p, W = this.di, A = {}; for (const d of o.dishes || []) A[d.k] = +d.p || 0; const lk = o.bare ? 0 : lastKind(+o.left); for (const w of W) { const i = w.i, k = DK[i]; let p = P[i]; if (LAST.includes(i)) p = P.L; if (!p) { w.on = 0; continue; } w.x = p[0]; w.z = p[1]; if (snap) { const has = k ? A[k] > 0 && !o.bare : i === 13 ? 1 : lk === i; w.on = has ? 1 : 0; w.f = w.on; w.y = 0; w.m = 0; w.t = w.dl = 0; w.dx = w.tx = w.ty = w.dz = 0; w.st = w.on; w.rg = w.fg = 0; const r = k ? A[k] / PB[k] : 1; w.a = clamp(r || 0, .3, 2); w.s = k && i !== OKI ? clamp(pow(max(r, .05) || 1, .28), .80, 1.09) : 1; } } this.wr = 1;
  }
  _out(i, dl) { const w = this.di[i]; w.m = 2; w.t = 0; w.dl = dl; const s = w.x < -.4 ? -1 : 1; w.sx = s; const C = this.C; if (C && !LAST.includes(i) && i !== 13) { const f = FP[i] || [0, .075, .16]; C.uRc.value[i].set(w.x, w.z, f[1] * w.s, f[2] * w.s); w.rg = i === OKI ? .55 : 1; w.fg = HOT[i] || 0; } this.wr = 1; if (this.still) { w.on = 0; w.f = 0; w.m = 0; w.st = 0; this.lw0 = 0; } }
  _write() {
    const S = this.C; if (!S) return; this._grp(); const D = S.uDs.value, R = S.uDr.value, G = S.uRg.value, Y = S.uYu.value; for (const w of this.di) { D[w.i].set(w.x + w.dx, w.y, w.z + (w.dz || 0), (w.m || w.mv ? -1 : 1) * w.s); R[w.i].set(w.tx, w.ty, w.on ? w.f : 0, w.a); G[w.i].set(w.rg, w.fg, w.i * 1.37 + 3, 0); Y[w.i].x = w.on ? w.st * w.f : 0; } const t = this.tray, l = this._lay(); S.uZp.value.set(t.x, t.y, t.z, t.on ? 1 : 0); S.uZs.value.set(l.hw, l.hd, l.mk, 0); S.uZm.value = t.m ? 1 : 0; this.zen?.forEach((z, i) => { z.visible = i === this.ly && !!t.on; this.shz[i].visible = z.visible; }); S.uFi.value = this.fi; S.uTa.value.set(1 - .15 * (this.lit || 0), this.mark, this.lit || 0, 0);
    [5, 11].forEach((k, i) => { const w = this.di[k]; S.uFx.value[i].set(w.x, w.z + .5 * w.s, w.on ? this.fi * w.f * max(0, 1 - w.y * 3) : 0, 0); }); const st = this.di.some(w => w.on && w.st > .01 && FP[w.i]?.[4]); if (this.yu) { this.yu.visible = st; this.hi.visible = this.fi > .02 && (!!this.di[5].on || !!this.di[11].on); }
  }
  /* ── 季節・灯り ── */
  _apply() { const s = SEA(this.o.month), S = this.C; if (!S) return; this._ix(); S.uSea.value = s; for (const i in PAL) { const c = lin(PAL[i][s]); S.uPal.value[i].set(c[0], c[1], c[2], 1); } if (this.sea !== s && this.mk && this.booted) { this.sea = s; for (const _ of this.mk.paint(s, .004)) void _; } this.fi = this._fire() ? 1 : 0; this._light(); this.wr = 1; this.nH = min(this.nH, 2); }
  // 並びを、手前の皿から順に・皿の中では中身から器の順にする（かくれる所を描かずにすむ）
  * _sort(g, I) {
    const A = g.attributes.aI.array, P = LAY[0].p, N = I.length, n = new Uint32Array(ND + 1); for (let i = 0; i < N; i += 3) { n[A[I[i] * 4]]++; if ((i & 131071) === 131070) yield; }
    const z = i => (P[i] || P.L)[1], O = [...Array(ND).keys()].filter(i => n[i]).sort((a, b) => z(b) - z(a)), e = new Uint32Array(ND), R = new I.constructor(N); R.S = []; let k = 0; for (const i of O) { R.S.push([i, k, k + n[i] * 3]); k += n[i] * 3; e[i] = k; }
    for (let i = 0; i < N; i += 3) { const d = A[I[i] * 4], q = e[d] -= 3; R[q] = I[i]; R[q + 1] = I[i + 1]; R[q + 2] = I[i + 2]; if ((i & 65535) < 3) yield; } return R;
  }
  // いま見えない物（ほかの季節のかざり・ほかの「最後のひと皿」）を、描く並びから抜く
  _ix() {
    const g = this.oG, s = SEA(this.o.month), lk = this.o.bare ? 0 : lastKind(+this.o.left), key = s + '|' + lk; if (!g || this.ik === key) return; this.ik = key; const A = g.attributes.aI.array; for (const [b, F] of [[g, this.I0], [g.lo, this.J0]]) { const a = b.index.array, R = b.R = []; let n = 0; for (const [id, i0, i1] of F.S) { if (id > 13 && id < 18 && id !== lk) continue; const n0 = n; for (let i = i0; i < i1; i += 3) { const x = A[F[i] * 4 + 2]; if (x > 0 && x < 5 && x - 1 !== s) continue; a[n] = F[i]; a[n + 1] = F[i + 1]; a[n + 2] = F[i + 2]; n += 3; } if (n > n0) R.push([id, n0, n - n0]); } b.setDrawRange(0, n); b.index.needsUpdate = true; } this._grp();
  }
  // 描く組：ない皿は描かない。消えかけの皿だけ、点々で消す材質（映りこみと同じ軽い物）で描く
  _grp() {
    const g = this.oG, W = this.di; if (!g?.R) return; for (const b of [g, g.lo]) { const G = []; let l = null; for (const [id, s, n] of b.R) { const w = W[id]; if (!w.on || w.f < .02) { l = null; continue; } const m = b === g && w.f < .98 ? 1 : 0; if (l && l.materialIndex === m) l.count += n; else G.push(l = { start: s, count: n, materialIndex: m }); } b.groups = G; }
  }
  _fire() { return this.di[6].on && this.di[6].m !== 2 && (this.di[5].on || this.di[11].on); }
  _light() { const g = this.U.uG.value, s = SUN[SEA(this.o.month)]; g[0].set(.64, .58, .53); g[1].set(...s).multiplyScalar(.78); g[2].set(1.0, .72, .45).multiplyScalar(.92); g[3].set(1.0, .40, .10).multiplyScalar(1.0); this.bth = 1.05; }
  _sun() { const l = this._lay(); this.sun([-.58, .84, -.80], [0, .1, 0], max(l.hw, 3.2) + 1.0, max(l.hd, 2.6) + .9, 16); }
  /* ── カメラ ── */
  _view(k) {
    const a = this.aspect(), l = this._lay(), F = 24, tall = this.ly === 1; const mk = (x, y, z, h, pit, yaw, ap) => { const d = h / 2 / Math.tan(F * PI / 360), c = cos(pit); return [x + sin(yaw) * c * d, y + sin(pit) * d, z + cos(yaw) * c * d, x, y, z, h, d, ap]; };
    if (k === 'none') { const h = max(5.2, 6.0 / a); return mk(0, YT, -.5, h, .56, 0, .30); } if (k === 'last') { const i = lastKind(this.o.left) || 14, f = FP[i], w = this.di[i], W = max(f[5] * 2, .95) * 1.42; return mk(w.x, .07 + f[3] * .22, w.z, max(W / a, f[6] * 2 * 1.42 + f[3] * .6, .82), .60, .10, 1.05); }
    if (KD[k]) { const I = KD[k], x = I.reduce((s, i) => s + this.di[i].x, 0) / I.length, z = I.reduce((s, i) => s + this.di[i].z, 0) / I.length; if (I.length > 2) { const x0 = min(...I.map(i => this.di[i].x - .6)), x1 = max(...I.map(i => this.di[i].x + .6)); return mk((x0 + x1) / 2, .2, z, max((x1 - x0) / a * 1.04, 2.0), .62, 0, .55); } const i = I[0], w = this.di[i], f = FP[i]; return mk(w.x, f[3] * .42, w.z, max(f[5] * 2.5 / a, f[6] * 1.9 + f[3] * 1.1, 1.2), .60, w.x > 1 ? .16 : w.x < -1 ? -.16 : 0, .80); }
    const p = tall ? .84 : .75, [s, d] = this._fit(p, a, F); return mk(0, s * cos(p), -s * sin(p), 2 * d * Math.tan(F * PI / 360), p, 0, .42);
  }
  // お膳のふちと、背の高い皿が、ちょうど入る遠さと、上下のずらし
  _fit(p, a, F) {
    const k = this.ly + '|' + a.toFixed(3); if (this.ft?.k === k) return this.ft.v; const l = this._lay(), tf = Math.tan(F * PI / 360), P = []; for (const x of [-1, 1]) for (const z of [-1, 1]) P.push([x * (l.hw + .10), .16, z * (l.hd + .10)]); P.push([0, -.42, l.hd + .12]); for (const i in l.p) if (+i && FP[i]) P.push([l.p[i][0], FP[i][3] * 1.02, l.p[i][1] - FP[i][6] * .5]); const sp = sin(p), cp = cos(p); let lo = 4, hi = 60, s = 0;
    for (let n = 0; n < 26; n++) { const d = (lo + hi) / 2; let mxx = 0, y0 = 0, y1 = 0; for (let j = 0; j < 5; j++) { y0 = 9; y1 = -9; mxx = 0; for (const [x, y, z] of P) { const dy = y - s * cp, dz = z + s * sp, w = d - (dy * sp + dz * cp), Y = (dy * cp - dz * sp) / (w * tf); y0 = min(y0, Y); y1 = max(y1, Y); mxx = max(mxx, abs(x) / (w * tf * a)); } s += (y0 + y1 - .06) / 2 * d * tf; } if (mxx > .975 || (y1 - y0) / 2 > .90) lo = d; else hi = d; } this.ft = { k, v: [s, hi] }; return this.ft.v;
  }
  _cam(dt, snap) { const g = this._view(this.f0); if (!this.cur || snap || this.still) this.cur = g; else { const k = 1 - Math.exp(-dt * (this.f0 === 'last' || this.f0 === 'none' ? 3.0 : 4.6)); let d = 0; this.cur = this.cur.map((v, i) => { d = max(d, abs(g[i] - v)); return v + (g[i] - v) * k; }); if (d < .0016) this.cur = g; else this.cm = 1; } const [px, py, pz, tx, ty, tz, h, d, a] = this.cur, yw = this.yw * .42, x = px - tx, z = pz - tz, y = py - ty, pt = this.pt * .16, r = hypot(x, z), e = clamp(Math.atan2(y, r) + pt, .28, 1.35), D = hypot(r, y), an = Math.atan2(x, z) + yw; void h; this.setCam([tx + sin(an) * cos(e) * D, ty + sin(e) * D, tz + cos(an) * cos(e) * D], [tx, ty, tz], 24, .3, 60); this.foc.d = d; this.foc.a = a * 2.2; this.foc.r = .0155; }
  resize() { if (!this.C) return; const n = this.aspect() < 1.12 ? 1 : 0; if (n !== this.ly || !this.sl) { this.ly = n; this.sl = 1; this._place(0); this._write(); this._sun(); for (const w of this.di) if (w.rg) this.C.uRc.value[w.i].set(w.x, w.z, this.C.uRc.value[w.i].z, this.C.uRc.value[w.i].w); } this._cam(0, 1); }
  /* さわった皿 */
  pick(x, y) { const [o, d] = this.ray(x, y); let b = null, bd = 1; for (const w of this.di) { if (!w.on || w.m || !FP[w.i] || w.i === 13) continue; const f = FP[w.i]; for (const q of [.15, .5, .9]) { const t = (f[3] * q * w.s - o[1]) / d[1], X = (o[0] + d[0] * t - w.x) / (f[5] * w.s), Z0 = (o[2] + d[2] * t - w.z) / (f[6] * w.s), r = f[0] ? hypot(X, Z0) : max(abs(X), abs(Z0)); if (r < bd) { bd = r; b = w.i; } } } return b === null ? null : DK[b] || 'last'; }
  /* ── 1コマごと ── */
  tick(dt) {
    if (!this.C || !this.food) return 0; let mv = 0, slow = 0; this.cm = 0; this._cam(dt); for (const w of this.di) {
      w.mv = 0; if (w.m) { mv = 1; if (w.dl > 0) { w.dl -= dt; continue; } w.t = min(1, w.t + dt / (w.m === 1 ? .40 : .46)); const t = w.t; if (w.m === 1) { const e = 1 - pow(1 - t, 3); w.y = (1 - e) * 1.25; w.f = smooth(0, .30, t); w.tx = (1 - e) * .10; if (t >= 1) { w.m = 0; w.y = 0; w.f = 1; w.tx = 0; w.mv = 1; } } else { const e = t * t, lift = 1 - pow(1 - min(1, t * 1.6), 2); w.y = lift * .55 + e * 2.7; w.dx = w.sx * e * 1.5; w.dz = -e * .7; w.tx = -.22 * e; w.ty = -w.sx * .20 * e; w.f = 1 - smooth(.52, 1, t); w.st = max(0, 1 - t * 3); if (t >= 1) { w.m = 0; w.on = 0; w.f = 0; w.y = 0; w.dx = w.dz = w.tx = w.ty = 0; } } this.wr = 1; } else if (w.on && w.st < 1) { w.st = min(1, w.st + dt * .9); this.wr = 1; }
      if (w.fg > 0 && !this.still) { w.fg = max(0, w.fg - dt * .16); slow = 1; this.wr = 1; }
    }
    const t = this.tray; if (t.m === 2) { mv = 1; t.t = min(1, t.t + dt / .75); const e = t.t * t.t; t.y = .30 * smooth(0, .4, t.t) + e * 3.6; t.z = -e * 3.4; t.x = e * .8; if (t.t >= 1) { t.m = 0; t.on = 0; this.mark = 1; } this.wr = 1; } const fg = this._fire() ? 1 : 0; if (abs(fg - this.fi) > .001) { this.fi = this.still || !dt ? fg : clamp(fg, this.fi - dt * 4.5, this.fi + dt * 2.2); slow = 1; this.wr = 1; }
    { const k = this.mark ? 1 : 0, l = this.lit || 0; if (l !== k) { this.lit = this.still || !dt ? k : clamp(k, l - dt * 3, l + dt * .9); slow = 1; this.wr = 1; } }   // お膳が下がると、障子の光だけが残る
    if (this.wr) { this._write(); this.wr = 0; if (mv || !this.lw0) this.shD = this.rfD = 1; } if (this.lw && !mv) { this.shD = this.rfD = 1; } this.lw = mv; this.lw0 = 1; this.sb = mv; if (slow) this.redo = max(this.redo, 2); this.nMax = slow ? 16 : 48; if (mv || this.cm) { this.rfD = 1; } return mv || this.cm ? 1 : 0;
  }
}
void V4; void lerp; void sqrt; void Z; void ID;
