// 博物館 3D：元の計算（model.js）を、大広間の3Dの博物館にうつす
import { THREE, Cine, V3, clamp, lerp, damp, smooth, rng } from '../../assets/cine/core.js';
import { Sky } from '../../assets/cine/sky.js';
import { Snd } from '../../assets/cine/sound.js';
import { qs, tour } from '../../assets/cine/kit.js';
import { useMats } from '../../assets/cine/mats.js';
import { Crowd } from '../../assets/cine/crowd.js';
import { motes } from '../../assets/cine/nature.js';
import { g as M } from './model.js';
import { U, PI, TAU, SP } from './look.js';
import { Hall, HW, HD, HH, EX0 } from './hall.js';
import { Show, Marks, materials, lamps } from './show.js';
const H = Math.hypot, og = qs.get('og'), st = M.st, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), X = c2 => (c2 % M.COLS - 4.5) * U, Z = c2 => ((c2 / M.COLS | 0) - 4) * U;
export const S = { auto: false, cam: 'all', light: 'day', slow: true, sp: 0, skip: null, sel: -1, pick: null }, hooks = {}, set = {}, go = {}; export let c, snd;
let sky, hall, show, marks, crowd, mats, dust, gk = '', key = '', hov = -1, LD = V3(0, 1, 0), hNow = 10, skyH = -9, skyT = -9, nt = 0, ntG = 0, P = new Map(), ghosts = [], slots = new Map(), fol = null, trail = [], lb = {}, lastD = null, lastDay = -1, dt0 = 0, spdNow = 1, v1 = V3(), v2 = V3(), eP = V3(), eL = V3(), eF = 40, snapE = true, skyEnv = null, bakeN = -1, hearts = [];
const tag = () => document.getElementById('view3d'), near = () => S.cam === 'near' || S.cam === 'follow' || S.cam === 'eye';
export async function boot() {
  window.__lo = []; const Lo = p => { hooks.load?.(p); window.__lo.push([p, performance.now() | 0]); }, nx = () => new Promise(r => setTimeout(r, 0)); c = new Cine(tag(), { fov: 30, near: .25, far: 1500, look: { lift: [.004, .002, 0], gain: [1.04, 1.0, .95], sat: 1.10, con: .16, vig: .24 }, bloom: .5, threshold: 1.15, ao: 1.0, aoR: .9, aoFar: 110, dof: 0, minDist: 2.6, maxDist: 110, minPh: .02, maxPh: 1.55, wide: .1, shadow: 2048, grain: .008 }); useMats(c); Lo(.04); await nx();
  sky = new Sky(c, { sun: sunAt(10), turb: 1.6, clouds: .40, cirrus: .7, seed: 8, fog: .0005, fogH: 0, ground: 0x6f8a4a, area: 30, power: 1, envK: 1, moon: { el: 52, az: -34 }, moonK: 2.4, moonPower: 1.7, drift: .0005 }); Lo(.1); await nx();
  mats = materials(); hall = new Hall(c, M, mats); await hall.build(nx, Lo); lamps(hall.lampG, mats.matte); show = new Show(c, M, mats); marks = new Marks(c); crowd = new Crowd(c, 280, { hi: c.q >= 3 ? 1 : 0 }); crowd.o.material.envMapIntensity = .8; dust = motes(c, 'dust', { n: c.q >= 2 ? 260 : 120, box: [14, 8, 26], center: [0, 4, 0] }); if (dust?.o) dust.o.userData.noMirror = true;
  Lo(.62); await nx(); if (og) ogSet(); const ids = [...new Set(st.g.filter(t => t && t !== 'path'))]; for (let i = 0; i < ids.length; i++) { show.ensure(ids[i]); Lo(.62 + .3 * (i + 1) / ids.length); await nx(); }
  lb.h = c.label('', [0, 0, 0], { cls: 'hk-l' }).show(false); lb.n = c.label('', [0, 0, 0], { cls: 'hk-l' }).show(false); snd = new Snd(document.getElementById('kSnd')); snd.bed?.('hum', { f: 380, q: .4, v: 0, lfo: .17 }); snd.bed?.('air', { f: 160, q: .5, v: 0 });
  const cv = c.canvas; cv.tabIndex = 0; cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', '3Dの博物館。マス目をタップすると、えらんだ展示や通路を置けます。矢印キーでマスをえらび、Enterキーで置けます'); pick(cv);
  M.spd = speed; M.fx = v => { leave(v); return true; }; skyEnv = c._env; c._env = null; for (const m of hall.outM) { m.envMap = skyEnv.texture; } relight(true); rebuild(); cam(true); c.on(tick); window.V = { S, c, M, hall, show, crowd, hooks, set, halt, auto, P, SP, cell: c2 => prj(X(c2), 0, Z(c2)), get fol() { return fol; }, get ghosts() { return ghosts; }, relight, demo() { M.quiet = true; demo(); key = ''; }, near1, seekT(m) { S.skipV = 200; S.skip = () => M.D && M.D.t >= m; } }; c.start(); Lo(1); if (!og) show.warm(M.EX.map(e => e.id).concat(['rest', 'shop', 'wc']));
}
// ───── 光：時刻で日が動く。夜の博物館は、月と展示の明かりだけ ─────
const sunAt = h => ({ el: 58 * Math.sin(PI * clamp((h - 5.2) / 13.6)), az: 62 - (h - 9.5) * 16.5 });
const hour = () => S.hh ?? (M.D ? 9.5 + Math.min(M.D.t + clamp(M.acc), 500) / 60 : 10);
function relight(full) {
  const n = S.light === 'night' ? 1 : 0, h = hour(), s = n ? { el: -24, az: -60 } : sunAt(h); skyH = h; sky.set({ sun: s, fog: n ? .0010 : .0005, power: 1.0 }, false); LD.copy(c.sunL.position).sub(c.sunL.target.position).normalize();
  if (full || n !== bakeN) { bakeN = n; if (full !== true || n) { sky.set({}, true); const t = c._env; c._env = null; for (const m of hall.outM) m.envMap = t.texture; if (skyEnv && skyEnv !== t) skyEnv.dispose(); skyEnv = t; } c.env(hall.envScene(n), 1); } lightK();
}
function lightK() { const n = ntG, ev = smooth(15.6, 17.8, hNow) * (1 - n), k = lerp(lerp(.70, .56, ev), near() ? 1.15 : .74, n); c.envK(k); for (const m of hall.outM) { m.envMapIntensity = lerp(1, .55, n); if (m.color) { m.userData.c0 ||= m.color.clone(); m.color.copy(m.userData.c0).multiply(cN.setRGB(lerp(1, .42, n), lerp(1, .50, n), lerp(1, .74, n))); } } if (c.sunL) { SP.qK.value = lerp(lerp(.80, 1.05, ev), 2.1, n); SP.qN.value = n; } hall.ru.k.value = lerp(lerp(.30, .34, ev), .16, n); const S2 = sky.sunCol; if (!n) { const m = Math.max(S2.x, S2.y, S2.z, .001); hall.ru.col.value.set(S2.x / m, S2.y / m, S2.z / m).multiplyScalar(1); } else hall.ru.col.value.set(.42, .55, .95); hall.ru.d.value.copy(LD); hall.lampM.color.setScalar(lerp(.35 + ev * 1.4, 2.6, n)); show.cone.o.material.uniforms.k.value = lerp(lerp(.012, .035, ev), .085, n); c.mFin.uniforms.ex.value = lerp(lerp(1.06, 1.16, ev), 1.42, n); }
// 影の計算をする範囲を、見ている所に合わせる
function shade(x, y, z, a) { const l = c.sunL; if (!l) return; const s = l.shadow.camera, q = a * 2 / 2048; if (Math.abs(s.right - a) > a * .02) { s.left = s.bottom = -a; s.right = s.top = a; s.near = 1; s.far = 130; s.updateProjectionMatrix(); l.shadow.normalBias = a / 700; } v1.set(Math.round(x / q / 4) * q * 4, y, Math.round(z / q / 4) * q * 4); l.target.position.copy(v1); l.position.copy(v1).addScaledVector(LD, 62); l.target.updateMatrixWorld(); }
// ───── 時間の速さ ─────
function speed(v) { let s = v; if (S.skip) { if (S.skip()) S.skip = null; else return spdNow = S.skipV || 60; } if (S.auto && S.sp) s = S.sp; else if (S.slow && near()) s = Math.min(s, .4); return spdNow = s; }
function rebuild() { const k = st.g.join() + '|' + Array.from(M.A.reach).join(); if (k === gk) return; const first = !gk; gk = k; show.set(!first && !M.quiet); hall.setGrid(st.g, M.A); if (S.sel >= 0 && !isEx(st.g[S.sel])) S.sel = -1; slots.clear(); for (const o of P.values()) o.sk = null; }
const isEx = t => !!t && t !== 'path';
// ───── 来館者 ─────
const CH = (h, s, l) => new THREE.Color().setHSL(h / 360, s, l).getHex(THREE.SRGBColorSpace), SK = [0xfbe3cc, 0xf8dabd, 0xf8dabd, 0xf4d0b0, 0xecc39c, 0xb98562], HR = [0x1d1613, 0x2b1d16, 0x3f2a1c, 0x5b3a22, 0x15151a, 0x8a8a8a], PT = [0x2f3a4f, 0x4a5568, 0x6b5a48, 0x23262d, 0x7b8794, 0x8d7b63];
function look(v) { const r = rng(v.id * 131 + 7); return { h: v.kid ? 1.12 + r() * .25 : 1.55 + r() * .25, shirt: CH(v.hue, .50, .46), pants: PT[r() * PT.length | 0], skin: SK[r() * SK.length | 0], hair: HR[r() * HR.length | 0], shoe: r() < .5 ? 0x2a2a30 : 0xe8e4da, r: r(), w: 1.25 + r() * .3 }; }
const LAT = [0, .62, -.62, 1.22, -1.22];
function slot(o, k) { if (o.sk === k) return o.si; free(o); let s = slots.get(k); if (!s) slots.set(k, s = []); let i = 0; while (s[i]) i++; s[i] = 1; o.sk = k; return o.si = i; } function free(o) { if (o.sk) { const s = slots.get(o.sk); if (s) s[o.si] = 0; o.sk = null; } }
// しせつの中での場所（しせつの正面が +z）
const SEAT = [[-.73, -.92, 0], [.73, -.92, 0], [0, -.92, 0], [-1.00, .74, PI / 2], [1.00, .74, -PI / 2], [-1.00, -.10, PI / 2], [1.00, -.10, -PI / 2]], CNT = [[-.3, 1.52], [.55, 1.52], [-1.0, 1.52], [.1, 2.0], [-.75, 2.05], [.95, 2.05]];
function goal(v, o) {
  const fr = spdNow > 60 ? 1 : clamp(M.acc, 0, 1); o.act = 0; o.hide = 0; o.hd = null;
  if (v.in >= 0) { const t = st.g[v.in], y = show.yaw[v.in], cs = Math.cos(y), sn = Math.sin(y), cx = X(v.in), cz = Z(v.in), W = (a, b) => [cx + a * cs + b * sn, cz - a * sn + b * cs]; if (t === 'rest') { const q = SEAT[slot(o, 'r' + v.in) % SEAT.length], w = W(q[0], q[1]); o.act = 4; o.hd = y + q[2]; return w; } if (t === 'shop') { const q = CNT[slot(o, 's' + v.in) % CNT.length], w = W(q[0], q[1]); o.hd = y + PI; return w; } o.hide = 1; const w = W((v.id & 1 ? .69 : -.69), .9); return w; }
  if (v.busy && v.face >= 0) { const dx = Math.sign(Math.round((X(v.face) - X(v.c)) / U)), dz = Math.sign(Math.round((Z(v.face) - Z(v.c)) / U)), i = slot(o, v.c + '_' + v.face), l = LAT[i % 5] + (i >= 5 ? .3 : 0) + (o.k.r - .5) * .16, d = U / 2 - .40 - Math.min(2, i / 5 | 0) * .62; o.hd = Math.atan2(X(v.face) - (X(v.c) + dz * l * .8), Z(v.face) - (Z(v.c) + dx * l * .8)); return [X(v.c) + dx * d + (dx ? 0 : l), Z(v.c) + dz * d + (dz ? 0 : l)]; }
  free(o); const f = v.mv ? fr : 1, ox = v.ox * U * .92, oz = v.oy * U * .92; return [lerp(X(v.p), X(v.c), f) + ox, lerp(Z(v.p), Z(v.c), f) + oz];
}
function leave(v) { const o = P.get(v.id); if (!o) return; free(o); P.delete(v.id); const k = v.sat >= 70 ? 3 : v.sat >= 50 ? 4 : 6; hearts.push({ x: v.c === M.ENT ? lerp(o.x, X(v.c), .8) : o.x, z: v.c === M.ENT ? lerp(o.z, Z(v.c), .8) : o.z, y: o.k.h + .35, k, t: 0 }); if (v.c === M.ENT && ghosts.length < 60 && spdNow < 130) { o.t = 0; o.id = v.id; ghosts.push(o); } if (fol === o) o.gone = 1; }
let used = 0;
function person(o, dt, tx, tz, hide) {
  const k = clamp(spdNow * 5, 3.2, 60), px = o.x, pz = o.z; o.x = damp(o.x, tx, k, dt); o.z = damp(o.z, tz, k, dt); const d = H(o.x - px, o.z - pz), sp = dt > 0 ? d / dt : 0; o.v = damp(o.v, Math.min(sp, 30), 9, dt); const mv = o.v > .28; let hd = o.hd; if (mv && (d > 1e-4) && (hd == null || H(o.x - tx, o.z - tz) > .5)) hd = Math.atan2(o.x - px, o.z - pz); if (hd != null) o.ry += wrap(hd - o.ry) * (1 - Math.exp(-(mv ? 9 : 6) * dt)); o.ph += d / (o.k.h * .94); const sit = o.act === 4 && !mv; o.al = damp(o.al, hide && H(o.x - tx, o.z - tz) < .5 ? 0 : 1, 9, dt); if (S.cam === 'eye' && o === fol) return;
  if (o.al < .05 || used >= crowd.max || (S.cam === 'near' && H(o.x - c.cam.position.x, o.z - c.cam.position.z) < 3.1)) return; const a = sit ? 4 : mv ? (o.v > 4.2 && spdNow > 3 ? 2 : 1) : o.act === 4 ? 0 : o.act; crowd.set(used++, { x: o.x, y: 0, z: o.z, ry: o.ry, h: o.k.h * (o.al > .95 ? 1 : o.al), act: a, speed: mv ? 0 : o.k.r * .4 + .7, ph: mv ? o.ph % 1 : o.k.r, skin: o.k.skin, hair: o.k.hair, shirt: o.k.shirt, pants: o.k.pants, shoe: o.k.shoe });
}
function people(dt, t) {
  const D = M.D; used = 0; marks.begin(); if (D !== lastD) { if (!D || !D.vs.length) for (const [i, o] of P) { free(o); P.delete(i); if (fol === o) o.gone = 1; } lastD = D; }
  const seen = new Set(); if (D) for (const v of D.vs) { seen.add(v.id); let o = P.get(v.id); if (!o) { const k = look(v); o = { id: v.id, x: X(v.c) + v.ox * 3, z: Z(v.c) + v.oy * 3, ry: PI, v: 0, ph: k.r, k, al: 1 }; if (v.T <= 2) { o.x = EX0 + v.ox * 2.4; o.z = HD + 2.6; } P.set(v.id, o); } const [tx, tz] = goal(v, o); person(o, dt, tx, tz, o.hide); o.m = v; const y = o.k.h + .30 - (o.act === 4 ? .42 : 0); if (near() || spdNow <= 10 || !(v.id % 3)) { if (v.busy === 1) marks.add(o.x, y, o.z, .095, 0); else if (v.busy === 2 || v.wait > 1) marks.add(o.x, y, o.z, .10, 1); else if (v.st <= 4 && v.in < 0) marks.add(o.x, y, o.z, .11, 2); } }
  if (P.size > seen.size) for (const [i, o] of P) if (!seen.has(i)) { free(o); P.delete(i); if (fol === o) o.gone = 1; }
  // 帰る人：入口から外へ
  const w = clamp(spdNow * U, 1.3, 26); ghosts = ghosts.filter(o => { o.t += dt; const tz = HD + 16, dx = clamp(EX0 + (o.k.r - .5) * 1.8 - o.x, -1, 1), nz = Math.min(tz, o.z + w * dt); o.hd = null; o.act = 0; const k0 = spdNow; person(o, dt, o.x + dx * Math.min(1, dt * w), nz + .02, 0); void k0; o.z = Math.max(o.z, nz); return o.z < tz - .2 && o.t < 20; });
  hearts = hearts.filter(q => { q.t += dt * (spdNow > 20 ? 2 : 1); marks.add(q.x, q.y + q.t * .7, q.z, .24, q.k, clamp((1.5 - q.t) * 1.6)); return q.t < 1.5; });
  // 係の人：入口の案内と、売店の店員さん
  const staff = (x, z, ry, i, sh) => { if (used < crowd.max) crowd.set(used++, { x, y: 0, z, ry, h: 1.62 + (i % 3) * .05, act: 0, speed: .8, ph: (i * .37) % 1, skin: SK[i % 4], hair: HR[i % 4], shirt: sh, pants: 0x23262d, shoe: 0x1c1c20 }); }; staff(1.75, 15.15, PI + .5, 1, 0x24483a); for (let c2 = 0; c2 < M.NC; c2++) if (st.g[c2] === 'shop') { const y = show.yaw[c2]; staff(X(c2) + Math.cos(y) * .35 + Math.sin(y) * .28, Z(c2) - Math.sin(y) * .35 + Math.cos(y) * .28, y, c2 + 2, 0xc2362f); }
  crowd.count(used); crowd.flush(); for (let c2 = 0; c2 < M.NC; c2++) if (isEx(st.g[c2]) && !M.A.ok[c2]) marks.add(X(c2), 3.2 + .12 * Math.sin(t * 3), Z(c2), .50, 5); marks.end();
}
// ───── カメラ ─────
set.cam = v => { S.cam = v; key = ''; trail = []; if (v === 'follow' || v === 'eye') { if (fol?.gone) fol = null; if (S.pick === null && !fol) choose(); } hooks.view?.(); }; set.light = v => { S.light = v; hooks.view?.(); };
go.kNext = () => { const L = exList(); if (!L.length) return; S.sel = L[(L.indexOf(S.sel) + 1) % L.length]; key = ''; };
const exList = () => { const L = []; for (let i = 0; i < M.NC; i++) if (isEx(st.g[i])) L.push(i); return L.sort((a, b) => (M.TY[st.g[b]].a || 0) - (M.TY[st.g[a]].a || 0)); };
function cam(snap) {
  const a = c.cw / c.ch, tall = a < 1.15, k = [S.cam, tall, S.cam === 'near' ? S.sel + '_' + show.yaw[Math.max(0, S.sel)] : ''].join(); if (S.cam === 'near' && S.sel < 0) { const L = exList(); S.sel = L.length ? L[0] : -1; } c.free = S.cam === 'follow' ? followCam : S.cam === 'eye' ? eyeCam : null; if (k === key && !snap) return; const jump = snap || !key || lastF !== !!c.free; key = k; lastF = !!c.free; snapE = true; const T = f => Math.tan(f * PI / 360), F = (w, h, f) => Math.max(w / 2 / (T(f) * a), h / 2 / T(f)); let v;
  if (S.cam === 'top') v = { tgt: [0, 0, tall ? -.4 : .4], dist: F(38.5, tall ? 40 : 35.5, 24), th: 0, ph: 1.545, fov: 24 };
  else if (S.cam === 'near') { const s = S.sel, x = s >= 0 ? X(s) : 0, z = s >= 0 ? Z(s) : 0, y = s >= 0 ? show.yaw[s] : 0; v = { tgt: [x, st.g[s] === 'shop' ? 1.75 : 1.36, z], dist: (tall ? 5.9 : 5.3) * (st.g[s] === 'shop' || st.g[s] === 'wc' ? 1.28 : st.g[s] === 'space' ? 1.12 : 1), th: y + (S.nth ?? .42), ph: S.nph ?? .16, fov: tall ? 50 : 42 }; }
  else if (S.cam === 'all') v = S.ogv || { tgt: [tall ? .4 : 0, 0, tall ? .6 : .2], dist: tall ? F(41, 34, 30) : F(40, 26.5, 30) + 4, th: tall ? .30 : .36, ph: tall ? .80 : .60, fov: 30 };
  if (v) c.view(v, { snap: jump, k: 2.4 });
}
let lastF = false; function choose() { const L = [...P.values()].filter(o => !o.gone && o.m && !o.hide && (!S.pick || S.pick(o.m))), s = o => (o.m.busy ? 3 : 0) + o.m.want.length + (o.m.in >= 0 ? -6 : 0) - o.m.T * .05 + (o.m.kid ? -2 : 0) + o.k.r; fol = L.sort((a, b) => s(b) - s(a))[0] || null; trail = []; snapE = true; if (fol) { const d = fol.ry; for (let i = 8; i >= 0; i--) trail.push([fol.x - Math.sin(d) * i * .5, fol.z - Math.cos(d) * i * .5]); } }
function track() { if (!fol || fol.gone || (fol.hide && fol.al < .5)) { choose(); if (!fol) return false; } const q = trail[trail.length - 1]; if (!q || H(q[0] - fol.x, q[1] - fol.z) > .12) { trail.push([fol.x, fol.z]); if (trail.length > 90) trail.shift(); } return true; }
const wait = C => { eP.set(EX0, 2.4, HD - 1.2); v2.set(EX0, 1.6, 0); eye(C, 2, 50); };
function eye(C, k, f) { const e = snapE ? 1 : 1 - Math.exp(-k * dt0); if (snapE) C.userData.p = eP.clone(); else C.userData.p.lerp(eP, 1 - Math.exp(-3.2 * dt0)); C.position.copy(C.userData.p); eL.lerp(v2, e); eF = snapE ? f : damp(eF, f, 3, dt0); snapE = false; C.up.set(0, 1, 0); C.lookAt(eL); if (Math.abs(C.fov - eF) > .01) { C.fov = eF; C.updateProjectionMatrix(); } }
const facing = o => o.m && o.m.busy && o.m.face >= 0 ? o.m.face : -1, topY = t => ({ dino: 1.7, paint: 1.5, insect: 1.5, space: 1.7, armor: 1.45, train: 1.2 }[t] || 1.15);
function followCam(C) { if (!track()) return wait(C); const o = fol; let l = 0, i = trail.length - 1; const back = 3.3; let bx = o.x - Math.sin(o.ry) * back, bz = o.z - Math.cos(o.ry) * back; for (; i > 0; i--) { l += H(trail[i][0] - trail[i - 1][0], trail[i][1] - trail[i - 1][1]); if (l >= back) { bx = trail[i - 1][0]; bz = trail[i - 1][1]; break; } } const f = facing(o); if (f >= 0) { const dx = o.x - X(f), dz = o.z - Z(f), d = H(dx, dz) || 1; bx = lerp(bx, o.x + dx / d * 1.5, .75) + dz / d * .9; bz = lerp(bz, o.z + dz / d * 1.5, .75) - dx / d * .9; } const d = H(bx - o.x, bz - o.z); if (d < 1.7) { bx = o.x + (bx - o.x) / (d || 1) * 1.7; bz = o.z + (bz - o.z) / (d || 1) * 1.7; } eP.set(clamp(bx, -HW + .7, HW - .7), f >= 0 ? 2.15 : 2.35, clamp(bz, -HD + .7, HD + 5)); f >= 0 ? v2.set(lerp(o.x, X(f), .72), topY(st.g[f]), lerp(o.z, Z(f), .72)) : v2.set(o.x + Math.sin(o.ry) * 1.2, 1.25, o.z + Math.cos(o.ry) * 1.2); eye(C, 3.6, c.cw / c.ch < 1.15 ? 66 : 54); }
function eyeCam(C) { if (!track()) return wait(C); const o = fol, f = facing(o), y = o.k.h * .93 - (o.act === 4 && o.v < .3 ? .40 : 0); if (f >= 0) { const dx = o.x - X(f), dz = o.z - Z(f), d = H(dx, dz) || 1; eP.set(o.x + dx / d * .55, y, o.z + dz / d * .55); v2.set(X(f) + Math.sin(c.t * .35) * .35, topY(st.g[f]) + Math.sin(c.t * .27) * .18, Z(f) + Math.cos(c.t * .3) * .3); } else { eP.set(o.x, y + Math.abs(Math.sin(o.ph * PI * 2)) * .02 * clamp(o.v), o.z); v2.set(o.x + Math.sin(o.ry) * 5, y - .12, o.z + Math.cos(o.ry) * 5); } eye(C, 2.6, c.cw / c.ch < 1.15 ? 72 : 62); }
// ───── マスをえらぶ ─────
const prj = (x, y, z) => { v1.set(x, y, z).project(c.cam); return [(v1.x * .5 + .5) * c.cw, (.5 - v1.y * .5) * c.ch, v1.z]; }, GP = new THREE.Plane(V3(0, 1, 0), 0), cellOf = R => { if (!R.ray.intersectPlane(GP, v2)) return -1; const x = Math.floor(v2.x / U + 5), y = Math.floor(v2.z / U + 4.5); return x < 0 || y < 0 || x >= M.COLS || y >= M.ROWS ? -1 : y * M.COLS + x; }, canEdit = () => (S.cam === 'all' || S.cam === 'top') && !S.auto;
function put1(c2) { if (c2 < 0) return; const was = st.g[c2], ok = M.placeAt(c2, st.tool); if (ok) { hov = c2; snd?.note?.(st.g[c2] ? 660 : 330, { dur: .16, v: .10 }); } void was; }
function pick(cv) {
  let drag = false, seen = -1; c.tap((R, e) => { if (S.auto) return; if (S.cam === 'near') { const q = hitEx(R); if (q >= 0) { S.sel = q; key = ''; } return; } if (!canEdit() || seen >= 0) return; put1(cellOf(R)); void e; });
  const fill = q => { if (st.tool === 'erase' ? !!st.g[q] : !st.g[q]) M.placeAt(q, st.tool); };
  cv.addEventListener('pointerdown', e => { seen = -1; if (canEdit() && S.cam === 'top' && e.pointerType === 'mouse' && e.button === 0 && (st.tool === 'path' || st.tool === 'erase')) { drag = true; c.noDrag = true; drag = cellOf(c.ray(e)) + 1 || false; } });
  cv.addEventListener('pointermove', e => { if (!canEdit()) { hov = -1; return; } if (e.pointerType !== 'mouse') return; const q = cellOf(c.ray(e)); hov = q; if (drag && q >= 0 && q !== seen && !(seen < 0 && q === drag - 1)) { if (seen < 0) fill(drag - 1); fill(q); seen = q; } }); cv.addEventListener('pointerleave', () => { hov = -1; }); for (const k of ['pointerup', 'pointercancel']) addEventListener(k, () => { drag = false; c.noDrag = false; setTimeout(() => { seen = -1; }, 0); });
  cv.addEventListener('keydown', e => { if (!canEdit()) return; const d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -M.COLS, ArrowDown: M.COLS }[e.key]; if (d) { e.preventDefault(); if (hov < 0) hov = 4 * M.COLS + 5; else { const x = hov % M.COLS; if (!((d === -1 && x === 0) || (d === 1 && x === M.COLS - 1)) && hov + d >= 0 && hov + d < M.NC) hov += d; } } else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); put1(hov); } });
}
function hitEx(R) { let b = -1, bd = 1e9; const bx = new THREE.Box3(); for (let i = 0; i < M.NC; i++) if (isEx(st.g[i])) { bx.min.set(X(i) - 1.5, 0, Z(i) - 1.5); bx.max.set(X(i) + 1.5, 2.6, Z(i) + 1.5); if (R.ray.intersectBox(bx, v2)) { const d = v2.distanceTo(c.cam.position); if (d < bd && d > .3) { bd = d; b = i; } } } return b; }
// ───── 毎コマ ─────
function tick(dt, t) {
  dt0 = dt; rebuild(); if (M.D && st.play) speed(st.speed); const h = hour(), n = S.light === 'night' ? 1 : 0; ntG = M.RM ? n : damp(ntG, n, 3.5, dt); if (n !== bakeN) relight(false); hNow = Math.abs(h - hNow) > 2 ? h : damp(hNow, h, 6, dt); if (!n && Math.abs(h - skyH) > .03 && t - skyT > (spdNow > 8 ? .22 : .1)) { skyT = t; sky.set({ sun: sunAt(h) }, false); skyH = h; LD.copy(c.sunL.position).sub(c.sunL.target.position).normalize(); } if (Math.abs(ntG - n) > .002 || t - lkT > .25) { lkT = t; lightK(); }
  if (c.sunL && n) c.sunL.intensity = 1.7; people(dt, t); cam(); if (S.cam === 'near' && S.sel >= 0 && show.hiQ && t - selT > .5) { selT = t; show.ensure(st.g[S.sel], 1); } show.detail(near(), c.cam); show.tick(dt, t); hall.setHeat(M.heat); hall.ru.t.value = t; const u = hall.u, ed = canEdit(); u.gl.value = damp(u.gl.value, ed ? 1 : 0, 6, dt);
  if (ed && hov >= 0 && hov !== M.ENT) { u.hv.value.set(hov % M.COLS, hov / M.COLS | 0, 1, 0); const er = st.tool === 'erase' || st.g[hov] === st.tool; u.hc.value.set(...(er ? [1, .30, .18] : [.25, .85, .95])); lb.h.set(er ? (st.g[hov] ? M.TY[st.g[hov]].n + 'をけす' : 'あいているマス') : M.TY[st.tool].n + 'を置く').show(true); lb.h.p.set(X(hov), isEx(st.g[hov]) ? 3.3 : 1.4, Z(hov)); } else { u.hv.value.z = 0; lb.h.show(false); }
  if (S.cam === 'near' && S.sel >= 0 && !S.auto) { const id = st.g[S.sel], T = M.TY[id], w = M.D ? M.D.vs.filter(v => v.busy && v.face === S.sel).length : 0; lb.n.set(T.n + (T.ex ? (w ? `：いま${w}人が見ています` : `（${T.cat}）`) : '')).show(true); lb.n.p.set(0, c.ch < 420 ? -.42 : -.60, .5).unproject(c.cam); } else lb.n.show(false);
  hall.cull(c.cam.position); const cp = c.c0; if (S.cam === 'all' || S.cam === 'top') shade(0, 0, 0, S.cam === 'all' && cp.dist < 26 ? 16 : 25); else if (S.cam === 'near') shade(cp.tgt.x, 1, cp.tgt.z, 7); else shade(eL.x * .7 + c.cam.position.x * .3, 1, eL.z * .7 + c.cam.position.z * .3, 11); if (dust?.o) dust.o.visible = near(); hall.mir.on = near() || cp.ph < .5;
  if (st.dayNo !== lastDay) { if (lastDay >= 0 && st.play && !M.quiet && st.lastDay && st.dayNo === lastDay + 1) { const r = st.lastDay; hooks.say?.(`${r.d}日目がおわりました`, `来館者 ${r.n}人・人気度 ${M.starTxt(r.pop)} ${Math.round(r.pop)}点・満足度 ${r.sat.toFixed(0)}%`, 4.5); snd?.good?.(); } lastDay = st.dayNo; } hooks.data?.(); sound(dt);
}
const cN = new THREE.Color(); let selT = -9, lkT = -9, sv = [0, 0]; function sound(dt) { if (!snd?.vol) return; const n = M.D ? M.D.vs.length : 0, a = clamp(n / 40) * (near() ? .10 : .05), b = .03; [a, b].forEach((x, i) => { sv[i] = damp(sv[i], x, 2, dt); snd.vol(['hum', 'air'][i], sv[i]); }); }
// ───── 通しで見る（見せる用のならべ方。終わったら元にもどす） ─────
export const DEMO = (() => { const g = new Array(M.NC).fill(''), s = (x, y, t) => { g[y * 10 + x] = t; }; for (let x = 1; x < 9; x++) for (const y of [2, 4, 6]) s(x, y, 'path'); for (let y = 2; y < 7; y++) for (const x of [1, 8]) s(x, y, 'path'); s(3, 5, 'path'); s(5, 5, 'path'); s(4, 7, 'path'); g[M.ENT] = 'path'; [[4, 5, 'dino'], [4, 3, 'space'], [2, 5, 'armor'], [6, 5, 'meteor'], [6, 1, 'train'], [1, 1, 'insect'], [3, 1, 'stuffed'], [6, 3, 'paint'], [2, 3, 'paint'], [4, 1, 'shell'], [9, 4, 'mineral'], [0, 4, 'fossil'], [9, 6, 'pottery'], [0, 6, 'hands'], [9, 2, 'tools'], [0, 2, 'shell'], [6, 7, 'rest'], [2, 7, 'wc'], [5, 7, 'shop'], [8, 1, 'rest'], [7, 5, 'mineral'], [7, 3, 'pottery'], [3, 3, 'fossil']].forEach(q => s(...q)); return g; })();
let keep = null, auT = null; const PK = ['money', 'dayNo', 'fee', 'seed', 'tool', 'play', 'speed'];
function save() { if (keep) return; keep = { g: [...st.g], hist: st.hist, tot: st.tot, lastS: st.lastS, lastDay: st.lastDay, day: M.getDay(), cam: S.cam, light: S.light, sel: S.sel }; PK.forEach(k => { keep[k] = st[k]; }); M.quiet = true; }
function reset3() { for (const o of P.values()) free(o); P.clear(); ghosts = []; hearts = []; slots.clear(); fol = null; trail = []; lastD = null; }
function restore() { if (!keep) return; const k = keep; keep = null; S.cam = k.cam; S.light = k.light; S.sel = k.sel; S.sp = 0; S.skip = null; S.pick = null; S.nth = S.nph = S.hh = undefined; st.g = k.g; for (const q of ['hist', 'tot', 'lastS', 'lastDay', ...PK]) st[q] = k[q]; M.fresh(); M.relayout(); M.putDay(k.day); M.redo(); reset3(); lastDay = st.dayNo; M.quiet = false; key = ''; hooks.mark?.(); hooks.view?.(); }
const cell = id => st.g.indexOf(id), skip = (f, v = 40) => { S.skip = f; S.skipV = v; }, near1 = (id, th = .42, ph = .16) => { S.cam = 'near'; S.sel = cell(id); S.nth = th; S.nph = ph; key = ''; };
function demo() { st.g = [...DEMO]; st.tot = {}; st.hist = []; st.lastS = null; st.lastDay = null; st.dayNo = 5; st.fee = 800; st.seed = 77; M.fresh(); M.relayout(); st.play = true; reset3(); lastDay = st.dayNo; }
export function auto() {
  save(); demo(); S.cam = 'all'; S.light = 'day'; key = ''; hooks.view?.();
  auT = tour(S, hooks, [
    { s: 7, a: '自分だけの博物館', b: '14種類の展示と、通路・休けい所・売店・トイレをならべます', f: () => { S.cam = 'all'; S.sp = 1.6; skip(() => M.D && M.D.t > 95, 60); hooks.mark?.(); } },
    { s: 6.5, a: '目玉は、恐竜の骨格', b: '「見たい」と思う人が90%。いちばん人が集まります', f: () => { near1('dino', .62, .10); S.sp = .4; hooks.mark?.(); } },
    { s: 5.5, a: '宇宙', b: '星空の球の中を、惑星がまわっています', f: () => near1('space', -.35, .06) },
    { s: 5.5, a: 'よろい', b: 'かぶと・むね・こしを守る板を、赤い糸でつないでいます', f: () => near1('armor', .30, .10) },
    { s: 8, a: '来館者の目線で歩く', b: '見たい展示を、近い順に回ります', f: () => { S.cam = 'eye'; S.sp = .4; S.pick = v => !v.kid && v.want.length > 2 && v.in < 0; fol = null; key = ''; hooks.mark?.(); } },
    { s: 7, a: 'つかれたら、休けい所', b: '休けい所がないと、とちゅうで帰ってしまう人がふえます', f: () => { S.pick = null; near1('rest', .30, .30); S.sp = 1.2; } },
    { s: 7, a: '人が集まると、通路が混む', b: '1マスに5人以上で「混んでいる」。床が黄色から赤に光ります', f: () => { S.cam = 'top'; S.sp = 3; skip(() => M.D && M.D.t > 215, 90); key = ''; hooks.mark?.(); } },
    { s: 6.5, a: '夜の博物館', b: '明かりを落とすと、展示だけがうかび上がります', f: () => { S.light = 'night'; S.cam = 'all'; S.sp = 1.2; key = ''; hooks.mark?.(); } },
    { s: 6, a: '夜の、紫水晶', b: '石の中の空どうに、結晶がびっしり育っています', f: () => { near1('mineral', .25, .12); S.sp = .4; } },
    { s: 8, a: 'こうして、1日がすぎていきます', b: '帰る人の「♥」は大満足。人気度は、下のメーターで確かめられます', f: () => { S.light = 'day'; S.cam = 'all'; S.sp = 26; key = ''; hooks.mark?.(); } },
  ], () => { restore(); }); auT.start();
}
export function halt(say) { if (!S.auto && !keep) return; auT?.stop(); restore(); if (say) hooks.say?.(''); hooks.mark?.(); }
function ogSet() { M.quiet = true; demo(); S.cam = 'all'; S.ogv = { tgt: [-.4, .8, 1.0], dist: 27, th: .30, ph: .40, fov: 34 }; S.hh = 10.6; S.skipV = 60; S.skip = () => M.D && M.D.t > 130 && (st.play = false, true); if (og === '2') { S.cam = 'near'; } }
void HH; void TAU; void nt; void lastF;
