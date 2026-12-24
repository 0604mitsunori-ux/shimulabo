import { THREE, createView } from '../../assets/three/sim3d.js';
import { animator, ease, clamp, lerp, tone } from '../../assets/three/anim3d.js';
import { stage, crowd, merge, T, M, VC, bx, ball, canvas, tex, textSprite, seeded } from '../../assets/three/people3d.js';
const $ = id => document.getElementById(id), PI = Math.PI, Q = new URLSearchParams(location.search);

/*CORE*/
// 並ぶ場所は [x, z]（m）。客席は +z 側。1学級35人
const CLSN = 35, SP = 1.5;
const center = o => { const b = [0, 1].map(k => { const v = o.map(p => p[k]); return (Math.max(...v) + Math.min(...v)) / 2; }); return o.map(p => [p[0] - b[0], p[1] - b[1]]); };
const span = (o, k) => { const v = o.map(p => p[k]); return Math.max(...v) - Math.min(...v); };
const gap = o => { let m = 1e9; for (let i = 0; i < o.length; i++) for (let j = 0; j < i; j++) m = Math.min(m, Math.hypot(o[i][0] - o[j][0], o[i][1] - o[j][1])); return m; };
// 四角：1学級が 横5人×たて7人。学級ごとに横へならぶ。i番目は 学級→前の列→左から
function block(n, zig) { const K = Math.round(n / CLSN), o = []; for (let i = 0; i < n; i++) { const c = Math.floor(i / CLSN), j = i % CLSN, r = Math.floor(j / 5), q = c * 5 + j % 5; o.push([(q - (K * 5 - 1) / 2) * SP + (zig ? (r % 2 ? 0.25 : -0.25) * SP : 0), (3 - r) * SP]); } return o; }
// 円：何重かの輪。となりとの間がそろうように人数を分ける
function circle(n) { const m = Math.ceil(n / 40), g = 1.7, s = 1.2; let R = 2; while (Array.from({ length: m }, (_, k) => 2 * Math.PI * (R - k * g) / s).reduce((a, b) => a + b, 0) < n) R += 0.02; const w = Array.from({ length: m }, (_, k) => R - k * g), W = w.reduce((a, b) => a + b, 0); let left = n; const o = []; w.forEach((r, k) => { const c = k === m - 1 ? left : Math.round(n * r / W); left -= c; for (let i = 0; i < c; i++) { const t = 2 * Math.PI * i / c; o.push([r * Math.sin(t), r * Math.cos(t)]); } }); return o; }
// 7人の輪をたくさん
function rings(n) { let left = n / 7; const per = n > 120 ? 7 : 5, rows = []; while (left > 0) { const k = Math.min(per, left); rows.push(k); left -= k; } const o = [], d = 4.1; rows.forEach((k, r) => { for (let i = 0; i < k; i++) { const cx = (i - (k - 1) / 2) * d, cz = ((rows.length - 1) / 2 - r) * d; for (let j = 0; j < 7; j++) { const t = 2 * Math.PI * j / 7; o.push([cx + 1.4 * Math.sin(t), cz + 1.4 * Math.cos(t)]); } } }); return o; }
const lines = (n, L, f) => { const o = [], per = Math.floor(n / L); for (let l = 0; l < L; l++) { const c = per + (l < n - per * L ? 1 : 0); for (let i = 0; i < c; i++) o.push(f(i - (c - 1) / 2, l)); } return center(o); };
const vee = n => lines(n, Math.ceil(n / 26), (q, l) => [q * 0.86, Math.abs(q) * 0.42 - l * 1.7]);                 // 客席に向かって開くV字
const wave = n => lines(n, Math.ceil(n / 24), (q, l) => [q, 1.5 * Math.sin(q * 0.55) - l * 1.8]);                  // 横に長いS字
function cross(n) { const L = Math.ceil(n / 40), w = 1.2, a = PI5, r0 = (L - 1) / 2 * w / Math.tan(a) + 0.95, o = []; for (let i = 0; i < n; i++) { const k = i % (4 * L), q = k % 4, l = Math.floor(k / 4), r = r0 + Math.floor(i / (4 * L)) * 1.2, t = [a, Math.PI - a, Math.PI + a, -a][q], f = (l - (L - 1) / 2) * w; o.push([r * Math.cos(t) - f * Math.sin(t), r * Math.sin(t) + f * Math.cos(t)]); } return o; }
const PI5 = Math.PI / 5;
// 形の中に、同じくらいの間かくで n人を入れる（ink=ぬってある点。k平均法）
function fill(ink, n, s, maxW, maxH) {
  let r = 20261224; const rnd = () => { r = (Math.imul(r, 1664525) + 1013904223) >>> 0; return r / 4294967296; }, m = ink.length; if (!m) return null; const P = []; const d = new Float64Array(m).fill(1e9); let c = Math.floor(rnd() * m);
  for (let i = 0; i < n; i++) { P.push([...ink[c]]); let b = -1; for (let j = 0; j < m; j++) { const e = (ink[j][0] - P[i][0]) ** 2 + (ink[j][1] - P[i][1]) ** 2; if (e < d[j]) d[j] = e; if (d[j] > b) { b = d[j]; c = j; } } }
  for (let t = 0; t < 14; t++) { const S = P.map(() => [0, 0, 0]); for (const q of ink) { let b = 1e9, k = 0; for (let i = 0; i < n; i++) { const e = (q[0] - P[i][0]) ** 2 + (q[1] - P[i][1]) ** 2; if (e < b) { b = e; k = i; } } S[k][0] += q[0]; S[k][1] += q[1]; S[k][2]++; } S.forEach((q, i) => { if (q[2]) P[i] = [q[0] / q[2], q[1] / q[2]]; }); }
  const o = center(P), nn = o.map((p, i) => Math.min(...o.map((q, j) => i === j ? 1e9 : Math.hypot(p[0] - q[0], p[1] - q[1])))).sort((a, b) => a - b)[Math.floor(n * 0.3)], k = Math.min(s / nn, maxW / span(o, 0), maxH / span(o, 1));
  return o.map(p => [p[0] * k, p[1] * k]).sort((a, b) => Math.round(b[1] - a[1]) || a[0] - b[0]);
}
const inside = (P, x, y) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };
const inkOf = P => { const o = []; for (let y = -30; y <= 30; y++) for (let x = -30; x <= 30; x++) if (inside(P, x / 28, y / 28)) o.push([x / 28, y / 28]); return o; };
const star = n => fill(inkOf(Array.from({ length: 10 }, (_, i) => { const t = Math.PI * i / 5, q = i % 2 ? 0.46 : 1; return [q * Math.sin(t), -q * Math.cos(t)]; })), n, 1.05, 24, 19);
const heart = n => fill(inkOf(Array.from({ length: 60 }, (_, i) => { const t = Math.PI * i / 30; return [16 * Math.sin(t) ** 3 / 17, -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)) / 17]; })), n, 1.05, 24, 19);
// だれがどこに入るか。A=いまの場所、B=次の場所 → to[i]=B の番号
function hungarian(C) { const n = C.length, u = new Float64Array(n + 1), v = new Float64Array(n + 1), p = new Int32Array(n + 1), w = new Int32Array(n + 1); for (let i = 1; i <= n; i++) { p[0] = i; let j0 = 0; const m = new Float64Array(n + 1).fill(Infinity), used = new Uint8Array(n + 1); do { used[j0] = 1; const i0 = p[j0]; let d = Infinity, j1 = 0; for (let j = 1; j <= n; j++) if (!used[j]) { const c = C[i0 - 1][j - 1] - u[i0] - v[j]; if (c < m[j]) { m[j] = c; w[j] = j0; } if (m[j] < d) { d = m[j]; j1 = j; } } for (let j = 0; j <= n; j++) if (used[j]) { u[p[j]] += d; v[j] -= d; } else m[j] -= d; j0 = j1; } while (p[j0]); do { const j1 = w[j0]; p[j0] = p[j1]; j0 = j1; } while (j0); } const o = new Array(n); for (let j = 1; j <= n; j++) o[p[j] - 1] = j - 1; return o; }
function assign(how, A, B) {
  const n = A.length, id = A.map((_, i) => i); if (how === 'num') return id;                                       // 番号の順に、はしから入る
  // 左の列から順に入る：左から7人ずつ（四角ならたて1列）区切り、区切りの中では前後の順番を守る（紙の上でもできるやり方。2026-12-24 に √(人数÷2) 人ずつから変更＝動くきょりもぶつかりも少ない）
  if (how === 'lr') { const g = 7, by = (P, k) => (a, b) => P[a][k] - P[b][k] || a - b, sa = [...id].sort(by(A, 0)), sb = [...id].sort(by(B, 0)), o = []; for (let i = 0; i < n; i += g) { const x = sa.slice(i, i + g).sort(by(A, 1)), y = sb.slice(i, i + g).sort(by(B, 1)); x.forEach((q, k) => o[q] = y[k]); } return o; }
  return hungarian(A.map(a => B.map(b => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)));                               // きょりの2乗の合計がいちばん小さい入り方
}
const HIT = 0.5;                                    // 体の中心どうしが50cmより近づいたら「ぶつかりそう」
// 全員が同じカウントで出て、同じカウントで着く。まっすぐ動く間に、いちばん近づくとき（t=0〜1）ときょり
function hits(A, B, to) { const o = []; for (let i = 0; i < A.length; i++) for (let j = 0; j < i; j++) { const px = A[i][0] - A[j][0], pz = A[i][1] - A[j][1], q = B[to[i]], r = B[to[j]], vx = q[0] - r[0] - px, vz = q[1] - r[1] - pz, vv = vx * vx + vz * vz, t = vv ? Math.max(0, Math.min(1, -(px * vx + pz * vz) / vv)) : 0, d = Math.hypot(px + vx * t, pz + vz * t); if (d < HIT && t > 0.001 && t < 0.999) o.push([i, j, t, d]); } return o; }
const walkD = (A, B, to) => A.map((a, i) => Math.hypot(a[0] - B[to[i]][0], a[1] - B[to[i]][1]));
const WALK = 1.2, FAST = 1.53, needC = (d, bpm) => Math.max(8, Math.ceil(d / WALK * bpm / 60 / 8 - 1e-9) * 8);
// 目の場所 E=[x,y,z] から、顔（高さ1.27m、ひざをつくと0.97m）が見えるか。前の子の頭（はば約26cm）が目線をさえぎったら「かくれる」
function seen(P, dn, E, hs) { return P.map((p, i) => { const h = hs ? hs[i] : 1, fy = (dn[i] ? 0.97 : 1.27) * h, dx = p[0] - E[0], dz = p[1] - E[2], L = Math.hypot(dx, dz), ux = dx / L, uz = dz / L; for (let j = 0; j < P.length; j++) { if (j === i) continue; const ax = P[j][0] - E[0], az = P[j][1] - E[2], s = ax * ux + az * uz; if (s <= 0 || s >= L - 0.05) continue; if (Math.abs(ax * uz - az * ux) > 0.13) continue; if (E[1] + (fy - E[1]) * s / L < (dn[j] ? 1.10 : 1.40) * (hs ? hs[j] : 1)) return false; } return true; }); }
const kneel = (P, on) => { if (!on) return P.map(() => 0); const cut = P.map(p => p[1]).sort((a, b) => b - a)[Math.floor(P.length / 3) - 1]; return P.map(p => p[1] >= cut - 1e-6 ? 1 : 0); };   // 前の3分の1（同じ列は全員）
const AUD = [0, 1.5, 18], DAI = [0, 2.6, 17];       // まん中の客席で立って見る目の高さ／朝礼台（約1.1m）の上に立った目の高さ
const FORMS = { block: n => block(n), zig: n => block(n, true), circle, rings, vee, wave, cross, star, heart };
/*END*/

// ---------------------------------------------------------------- 舞台（校庭）
const S = { mode: 'move', k: 2, form: 'circle', how: 'num', cnt: 16, bpm: 120, dn: 0, gray: 1, snd: 0, moji: '50' };
{ const m = Q.get('mode'); if (['move', 'view', 'moji'].includes(m)) S.mode = m; const k = +Q.get('k'); if (k >= 1 && k <= 4) S.k = k; if (FORMS[Q.get('form')]) S.form = Q.get('form'); if (['num', 'lr', 'near'].includes(Q.get('how'))) S.how = Q.get('how');  }
const VW = { persp: { tgt: [0, 0.4, 0.4], dist: 24, th: 0.28, ph: 0.47 }, top: { tgt: [0, 0, 0], dist: 24, th: 0, ph: 1.45 }, aud: { tgt: [0, 0.6, 0], dist: 24, th: 0, ph: 0.2 }, dai: { tgt: [0, 0.6, 0], dist: 24, th: 0, ph: 0.24 } };
const v = createView($('view'), { views: VW, camRow: '#camRow', bg: 0xcfe6f7, minDist: 5, maxDist: 75, near: 0.1, far: 400 });
const { scene, camera } = v, A = animator(v), rnd = seeded(77); stage(v, { size: 21, env: [0xcfe3f2, 0xe4f0ff, 0xfff4e2], sun: [-0.62, 1.1, 0.72], power: 3.0, hemi: 0.55, exposure: 1.02 });
scene.fog = new THREE.Fog(0xd8ebf8, 70, 210);
const add = (g, m, x = 0, y = 0, z = 0, cast = false) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; scene.add(o); return o; };
{ // 地面（砂の校庭）とトラックの線
  const g = canvas(512, 512, (c, w, h) => { c.fillStyle = '#dcc69c'; c.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const q = rnd(); c.fillStyle = q < 0.5 ? `rgba(120,92,50,${0.05 + rnd() * 0.09})` : `rgba(255,246,222,${0.06 + rnd() * 0.12})`; c.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2.2, 1 + rnd() * 2.2); } for (let i = 0; i < 26; i++) { const x = rnd() * w, y = rnd() * h, r = 20 + rnd() * 60, q = c.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(150,118,70,${0.05 + rnd() * 0.05})`); q.addColorStop(1, 'rgba(150,118,70,0)'); c.fillStyle = q; c.fillRect(x - r, y - r, r * 2, r * 2); } });
  const p = add(new THREE.PlaneGeometry(260, 200), M(0xffffff, { map: tex(g, [30, 23]), roughness: 0.97, envMapIntensity: 0.5 })); p.rotation.x = -PI / 2;
  const track = (r, w) => { const s = new THREE.Shape(), L = 9; const path = (o, q, c) => { o.moveTo(-L, -q); o.lineTo(L, -q); o.absarc(L, 0, q, -PI / 2, PI / 2, false); o.lineTo(-L, q); o.absarc(-L, 0, q, PI / 2, PI * 1.5, false); }; path(s, r + w / 2); const h = new THREE.Path(); path(h, r - w / 2); s.holes.push(h); return new THREE.ShapeGeometry(s, 48); };
  for (const r of [12.4, 13.5, 14.6, 15.7]) { const o = add(track(r, 0.09), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, polygonOffset: true, polygonOffsetFactor: -2 }), 0, 0.012, 0); o.rotation.x = -PI / 2; }
}
{ // 校舎・木・テント・万国旗ふうの三角の旗
  const sc = canvas(1024, 256, (c, w, h) => { c.fillStyle = '#efe7d8'; c.fillRect(0, 0, w, h); for (let f = 0; f < 3; f++) { const y = 26 + f * 76; c.fillStyle = '#d9cdb6'; c.fillRect(0, y + 60, w, 5); for (let i = 0; i < 16; i++) { const x = 14 + i * 63; if (i === 8 && f === 2) continue; const q = c.createLinearGradient(0, y, 0, y + 46); q.addColorStop(0, '#9cc3dd'); q.addColorStop(1, '#5f8fae'); c.fillStyle = q; c.fillRect(x, y, 50, 46); c.fillStyle = 'rgba(255,255,255,.85)'; c.fillRect(x + 24, y, 2.5, 46); c.fillRect(x, y + 14, 50, 2); if (rnd() < 0.5) { c.fillStyle = 'rgba(250,244,228,.8)'; c.fillRect(x, y, 13, 46); } } } c.fillStyle = '#6f5a44'; c.fillRect(518, 178, 62, 74); });
  add(bx(62, 11.6, 9), [0, 1, 2, 3, 4, 5].map(i => i === 4 ? M(0xffffff, { map: tex(sc), roughness: 0.9 }) : M(0xe6dccb)), 0, 5.8, -36, true); add(bx(63, 0.6, 10), M(0xc9bda6), 0, 11.8, -36);
  const ck = canvas(128, 128, c => { c.fillStyle = '#fff'; c.beginPath(); c.arc(64, 64, 60, 0, 7); c.fill(); c.strokeStyle = '#33404a'; c.lineWidth = 6; c.stroke(); for (let i = 0; i < 12; i++) { c.save(); c.translate(64, 64); c.rotate(i * PI / 6); c.fillStyle = '#33404a'; c.fillRect(-2, -52, 4, 9); c.restore(); } c.lineCap = 'round'; c.beginPath(); c.moveTo(64, 64); c.lineTo(42, 46); c.stroke(); c.lineWidth = 4; c.beginPath(); c.moveTo(64, 64); c.lineTo(64, 20); c.stroke(); });
  add(bx(5, 4, 3), M(0xe6dccb), 0, 13.6, -33.4); add(new THREE.CircleGeometry(1.45, 32), new THREE.MeshBasicMaterial({ map: tex(ck), transparent: true }), 0, 13.7, -31.88);
  const tr = [], G3 = [0x5f8f4e, 0x6f9d57, 0x4f8047]; for (let i = 0; i < 26; i++) { const x = -78 + i * 6.2 + rnd() * 2, z = Math.abs(x) < 34 ? -44 - rnd() * 4 : -28 - rnd() * 10, h = 3.2 + rnd() * 2.6; tr.push([new THREE.CylinderGeometry(0.16, 0.24, h, 7), 0x7a5a3c, T(x, h / 2, z)]); for (let k = 0; k < 3; k++) tr.push([new THREE.IcosahedronGeometry(1.7 + rnd() * 0.9, 1), G3[(i + k) % 3], T(x + (rnd() - 0.5) * 1.8, h + 0.6 + k * 0.7, z + (rnd() - 0.5) * 1.8, rnd() * 3, rnd() * 3)]); }
  add(merge(tr), VC({ roughness: 0.95, flatShading: true }), 0, 0, 0, true);
  const tn = []; for (const [x, z] of [[-27.5, -7], [-27.5, 0], [27.5, -7], [27.5, 0]]) { for (const a of [-1, 1]) for (const b of [-1, 1]) tn.push([new THREE.CylinderGeometry(0.045, 0.045, 2.3, 8), 0xb9c0c6, T(x + a * 1.7, 1.15, z + b * 2.6)]); const c = new THREE.ConeGeometry(2.6, 1.1, 4, 1); c.rotateY(PI / 4); tn.push([c, 0xffffff, T(x, 2.85, z, 0, 0, 0, 1.02, 1, 1.5)]); tn.push([bx(3.72, 0.32, 5.5), x < 0 ? 0xe5665a : 0xf7f7f5, T(x, 2.2, z)]); } add(merge(tn), VC({ roughness: 0.8 }), 0, 0, 0, true);
  const FC = [0xe5574a, 0x3f8fd8, 0xf2c230, 0x3fa565, 0xffffff, 0xf08a3c, 0x8a63c0], fg = [], tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.Float32BufferAttribute([-0.32, 0, 0, 0.32, 0, 0, 0, -0.78, 0], 3)); tri.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
  for (const [x0, z0, x1, z1] of [[-24, -17, 0, -20], [0, -20, 24, -17], [-24, -17, -30, 14], [24, -17, 30, 14]]) { const n = 26; for (let i = 0; i <= n; i++) { const u = i / n, x = lerp(x0, x1, u), z = lerp(z0, z1, u), y = 6 - 4 * 1.5 * u * (1 - u); fg.push([tri.clone(), FC[i % 7], T(x, y, z, 0, Math.atan2(-(z1 - z0), x1 - x0), 0)]); if (i) { const w = (i - 1) / n, d = Math.hypot(x1 - x0, z1 - z0) / n, yy = 6 - 6 * w * (1 - w); fg.push([bx(d * 1.01, 0.02, 0.02), 0xf4f4f0, T((x + lerp(x0, x1, w)) / 2, (y + yy) / 2, (z + lerp(z0, z1, w)) / 2, 0, Math.atan2(-(z1 - z0), x1 - x0), Math.atan2(y - yy, d))]); } } }
  for (const [x, z] of [[-24, -17], [0, -20], [24, -17], [-30, 14], [30, 14]]) fg.push([new THREE.CylinderGeometry(0.07, 0.09, 6.1, 8), 0xd8dde0, T(x, 3.05, z)]);
  add(merge(fg), VC({ side: THREE.DoubleSide, roughness: 0.8 }), 0, 0, 0, true);
}
{ // 客席の人たち（まん中はカメラの場所なのであける）と、朝礼台
  const a = [], SK = [0xf2c6a4, 0xe9b892], CL = [0x5b7fa6, 0xd98a7a, 0x8aa07a, 0xe8e2d4, 0x6d6a78, 0xc9a45c, 0x9fb7c9, 0x3f4a5a], HR = [0x2a1c15, 0x1d1512, 0x4a3626];
  for (let r = 0; r < 2; r++) for (let i = 0; i < 46; i++) { const x = -21 + i * 0.93 + (r ? 0.45 : 0) + rnd() * 0.2, z = 19.3 + r * 1.25 + Math.pow(Math.abs(x) / 21, 2) * -2 + rnd() * 0.2; if (rnd() < 0.12) continue; const h = r ? 1 : 0.62, c = CL[rnd() * CL.length | 0]; if (r) a.push([new THREE.CylinderGeometry(0.14, 0.12, 0.8, 8), 0x3b4250, T(x, 0.4, z)]); else a.push([bx(0.44, 0.2, 0.6), 0x3b4250, T(x, 0.12, z - 0.15)]); const y = r ? 0.8 : 0.2; a.push([new THREE.CylinderGeometry(0.17, 0.2, 0.58, 10), c, T(x, y + 0.29, z)]); a.push([ball(0.125, 8, 6), SK[i % 2], T(x, y + 0.76, z, 0, 0, 0, 0.9, 1.1, 0.95)]); a.push([ball(0.135, 8, 6), HR[i % 3], T(x, y + 0.8, z + 0.03, 0, 0, 0, 0.95, 1.05, 0.95)]); }
  add(merge(a), VC({ roughness: 0.85 }), 0, 0, 0, true);
  const d = [[bx(1.8, 0.08, 1.4), 0xb9c4cc, T(0, 1.06, 0)]]; for (const x of [-0.8, 0.8]) for (const z of [-0.6, 0.6]) d.push([bx(0.07, 1.05, 0.07), 0x8f9aa3, T(x, 0.52, z)]); for (let i = 0; i < 3; i++) d.push([bx(0.7, 0.05, 0.26), 0x9aa6af, T(0, 0.27 + i * 0.27, 1.45 - i * 0.26)]); const o = add(merge(d), VC({ roughness: 0.5 }), -3.2, 0, 17, true); o.name = 'dai';
}
const floorT = textSprite('客席の側', { flat: true, h: 1.05, color: '#fff', bg: null }); floorT.rotation.x = -PI / 2; floorT.position.set(0, 0.02, 11.2); scene.add(floorT);

// ---------------------------------------------------------------- 子どもたち・道すじ・印
const MAX = 140, C = crowd(scene, MAX, { seed: 33, pon: true, detail: 0.6 }), CLS = [0xe5574a, 0x3f8fd8, 0xf2c230, 0x3fa565], PON = [0xffc9bd, 0xc4e2ff, 0xfff1b0, 0xc6f0cf], GRAY = 0x8d979e, cls = i => Math.floor(i / CLSN);
const m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), p3 = new THREE.Vector3(), s3 = new THREE.Vector3(), cc = new THREE.Color();
const inst = (g, m, n, ro = 1) => { const o = new THREE.InstancedMesh(g, m, n); o.frustumCulled = false; o.count = 0; o.renderOrder = ro; scene.add(o); return o; };
const pathM = inst(bx(1, 0.012, 1), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.62, depthWrite: false }), MAX, 1), dotG = new THREE.CylinderGeometry(0.2, 0.2, 0.02, 20), dots = inst(dotG, new THREE.MeshBasicMaterial(), MAX, 2);
const ringG = new THREE.TorusGeometry(0.46, 0.055, 8, 28); ringG.rotateX(PI / 2); const alarm = inst(ringG, new THREE.MeshBasicMaterial({ color: 0xe0201a, toneMapped: false }), 160, 3);
const farPin = add(new THREE.ConeGeometry(0.2, 0.46, 4), new THREE.MeshBasicMaterial({ color: 0xe0201a, toneMapped: false })); farPin.rotation.x = PI; farPin.visible = false;
const farT = textSprite('', { h: 0.62, color: '#fff', bg: '#d2301f' }); farT.visible = false; scene.add(farT);
let N = 70, from = [], next = [], to = [], dist = [], hit = [], far = 0, st = 'plan', run = null, tour = null, back = null, waveT = -9, hidden = [];
const NAME = { block: '四角', zig: 'ちどり', circle: '円', rings: '7人の輪', vee: 'V字', wave: '波', cross: 'X字', star: '星', heart: 'ハート', moji: '人文字' };
let nowName = 'block', nextName = 'circle';
const pos = () => Array.from({ length: N }, (_, i) => [C.kids[i].x, C.kids[i].z]);
const cache = {}; const form = k => k === 'moji' ? mojiPts() : (cache[k + N] ||= FORMS[k](N));
function mojiPts() { const s = ([...S.moji].slice(0, 2).join('')) || '○'; const key = 'm' + s + N; if (cache[key]) return cache[key]; const W = 170 * [...s].length, H = 170, c = canvas(W, H, g => { g.font = '500 150px "Hiragino Kaku Gothic ProN","Yu Gothic","Meiryo",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, W / 2, H / 2 + 4); }), d = c.getContext('2d').getImageData(0, 0, W, H).data, ink = []; for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) if (d[(y * W + x) * 4 + 3] > 120) ink.push([x / 80, y / 80]); return cache[key] = ink.length > N ? fill(ink, N, 1.05, 27, 19) : circle(N); }

function fit() { const w = Math.max(span(from, 0), span(next, 0)), d = Math.max(span(from, 1), span(next, 1)), D = clamp(Math.max(w * 1.04, d * 1.35) + 5 + Math.max(0, w - 22) * 0.35, 17, 44); VW.persp.dist = VW.aud.dist = VW.dai.dist = D; floorT.position.z = Math.min(11.2, Math.max(...from.map(p => p[1]), ...next.map(p => p[1])) + 2); VW.top.dist = Math.max(w * 0.98, d * 1.6) + 4; const b = document.querySelector('#camRow button.on'); v.setView(b ? b.dataset.v : 'persp'); }
function paint() { // 服の色。グレーにする設定のときは、まん中の客席から顔がかくれる子をグレーに
  for (let i = 0; i < N; i++) { const h = S.gray && S.mode === 'view' && hidden[i]; C.shirt(i, h ? GRAY : CLS[cls(i)]); C.pon(i, S.mode === 'moji' ? 0xe62e22 : h ? 0xb9c1c6 : PON[cls(i)]); }
}
function look() { const P = to.map(k => next[k]); kneelNow = kneel(P, S.dn && S.mode === 'view'); const s = seen(P, kneelNow, AUD), t = seen(P, kneelNow, DAI); hidden = s.map(x => !x); return [s.filter(Boolean).length, t.filter(Boolean).length]; }   // 次の形に着いたときに、顔が見える子（客席・朝礼台）
let kneelNow = [];
function plan(b, name) { // いまの場所 from から、次の形 b への入り方を決める
  next = b; nextName = name; to = assign(S.how, from, next); dist = walkD(from, next, to); hit = hits(from, next, to); far = dist.indexOf(Math.max(...dist)); st = 'plan';
  const show = S.mode === 'move'; pathM.count = show ? N : 0; dots.count = show ? N : 0;
  if (show) for (let i = 0; i < N; i++) { const a = from[i], q = next[to[i]], L = Math.hypot(q[0] - a[0], q[1] - a[1]); qq.setFromAxisAngle(UP, Math.atan2(q[0] - a[0], q[1] - a[1])); pathM.setMatrixAt(i, m4.compose(p3.set((a[0] + q[0]) / 2, 0.024 + (i === far ? 0.006 : 0), (a[1] + q[1]) / 2), qq, s3.set(i === far ? 0.16 : 0.05, 1, Math.max(0.01, L)))); pathM.setColorAt(i, cc.set(i === far ? 0xe0201a : CLS[cls(i)])); dots.setMatrixAt(i, m4.compose(p3.set(q[0], 0.022, q[1]), qq.identity(), s3.set(1, 1, 1))); dots.setColorAt(i, cc.set(0xffffff)); }
  pathM.instanceMatrix.needsUpdate = dots.instanceMatrix.needsUpdate = true; if (pathM.instanceColor) pathM.instanceColor.needsUpdate = true; if (dots.instanceColor) dots.instanceColor.needsUpdate = true;
  farT.userData.set(`いちばん遠い子 ${dist[far].toFixed(1)}m`); fit();
}
function start(counts = S.cnt, done, quick) { // 全員が同じカウントで出て、同じカウントで着く
  run = { t: 0, dur: quick || counts * 60 / S.bpm, counts, done, quick, c: -1 }; st = 'run'; for (let i = 0; i < N; i++) C.kids[i].up = C.kids[i].ul = 0; ui();
}
const ramp = q => { const a = 0.07; return q < a ? q * q / (2 * a * (1 - a)) : q > 1 - a ? 1 - (1 - q) * (1 - q) / (2 * a * (1 - a)) : (q - a / 2) / (1 - a); };
function arrive() { const r = run; run = null; st = 'done'; nowName = nextName; hudOff(); alarm.count = 0; waveT = v.now; look(); ui(); paint(); if (r.done) r.done(); }
function rewind(then) { back = { t: 0, a: pos(), then }; st = 'back'; hudOff(); alarm.count = 0; ui(); }
const H = $('hudMsg'), hudOff = () => { H.style.display = 'none'; };
v.now = 0;
v.onFrame((t, dt) => {
  v.now = t; let near = 0;
  if (run) {
    run.t += dt; const q = Math.min(1, run.t / run.dur), e = run.quick ? ease.io(q) : ramp(q);
    for (let i = 0; i < N; i++) { const k = C.kids[i], a = from[i], b = next[to[i]]; k.x = lerp(a[0], b[0], e); k.z = lerp(a[1], b[1], e); }
    if (!run.quick) { const c = Math.min(run.counts - 1, Math.floor(run.t * S.bpm / 60)); if (c !== run.c && q < 1) { run.c = c; H.style.display = ''; H.innerHTML = `<b class="cnt">${c % 8 + 1}</b>${Math.floor(c / 8) + 1}回目の8カウント（ぜんぶで${run.counts}）`; if (S.snd) tone(c % 8 ? 660 : 990, 0.09, { type: 'square', vol: 0.06 }); } }
    if (S.mode === 'move') { for (const [i, j] of hit) { const a = C.kids[i], b = C.kids[j]; if (near < 160 && Math.hypot(a.x - b.x, a.z - b.z) < HIT) alarm.setMatrixAt(near++, m4.compose(p3.set((a.x + b.x) / 2, 0.06, (a.z + b.z) / 2), qq.identity(), s3.set(1, 1, 1))); } alarm.count = near; alarm.instanceMatrix.needsUpdate = true; }
    if (q >= 1) arrive();
  } else if (back) { back.t += dt; const e = ease.io(Math.min(1, back.t / 0.9)); for (let i = 0; i < N; i++) { C.kids[i].x = lerp(back.a[i][0], from[i][0], e); C.kids[i].z = lerp(back.a[i][1], from[i][1], e); } if (back.t >= 0.9) { const f = back.then; back = null; st = 'plan'; if (f) f(); else ui(); } }
  const wt = t - waveT;
  for (let i = 0; i < N; i++) {
    const k = C.kids[i]; let ry = PI, w = 0; if (run) { const b = next[to[i]], a = from[i], d = dist[i]; if (d > 0.15) { ry = Math.atan2(-(b[0] - a[0]), -(b[1] - a[1])); w = clamp(d / run.dur / 1.1, 0.25, 1.5); } } else if (back) w = 0.5;
    k.mv += (w - k.mv) * Math.min(1, dt * 9); let d = ry - k.ry; d = Math.atan2(Math.sin(d), Math.cos(d)); k.ry += d * Math.min(1, dt * 8);
    const u = run || back ? 0 : S.mode === 'moji' && st === 'done' ? 1 : clamp(1 - Math.abs(wt - 0.7 - (k.x + 15) * 0.085) / 0.55, 0, 1); k.up += (u - k.up) * Math.min(1, dt * 14); k.ul = k.up; const g = S.mode === 'view' && S.dn && !run && !back ? kneelNow[i] || 0 : 0; k.dn += (g - k.dn) * Math.min(1, dt * 7);
  }
  C.place(t); const f = C.kids[far], fs = S.mode === 'move' && !tour && st !== 'done'; farPin.visible = farT.visible = fs; if (fs) { farPin.position.set(f.x, 1.78 + Math.sin(t * 4) * 0.06, f.z); farPin.rotation.y = t * 1.6; farT.position.set(f.x, 2.45, f.z); const z = v.cam.dist * Math.max(1, 1.6 / camera.aspect) / 24; farT.scale.set(farT.userData.w * z, farT.userData.h * z, 1); }
  eye(dt);
});
// 客席・朝礼台からの目線
const fp = { on: false, k: 0, E: new THREE.Vector3(...AUD), G: new THREE.Vector3(...AUD), th: 0, ph: 0, d: 24 }, lm = new THREE.Matrix4(), fq = new THREE.Quaternion(), eu = new THREE.Euler(), o1 = new THREE.Vector3(), o2 = new THREE.Quaternion(), tg = new THREE.Vector3();
function eye(dt) {
  fp.k = clamp(fp.k + (fp.on ? 1 : -1) * dt / 0.9); const k = ease.io(fp.k); floorT.visible = k < 0.6; if (k <= 0) { if (camera.fov !== 35) { camera.fov = 35; camera.updateProjectionMatrix(); } return; }
  fp.E.lerp(fp.G, Math.min(1, dt * 5)); o1.copy(camera.position); o2.copy(camera.quaternion); lm.lookAt(fp.E, tg.set(0, 1.9, 0), UP); fq.setFromRotationMatrix(lm); eu.setFromQuaternion(fq, 'YXZ'); eu.y += (v.cam.th - v.views.aud.th) * 0.7; eu.x = clamp(eu.x - (v.cam.ph - fp.ph) * 0.6, -1.2, 1); fq.setFromEuler(eu);
  camera.position.lerpVectors(o1, fp.E, k); camera.quaternion.copy(o2).slerp(fq, k); const w = Math.max(9, span(next, 0) + 1.5), hh = Math.atan(w / 2 / 15.2), f = 2 * Math.atan(Math.tan(hh) / camera.aspect) * 180 / PI; camera.fov = lerp(35, clamp(f * v.cam.dist / Math.max(1, VW.aud.dist), 10, 80), k); camera.updateProjectionMatrix();
}
document.querySelectorAll('#camRow button').forEach(b => b.addEventListener('click', () => camTo(b.dataset.v)));
function camTo(k, snap) { fp.on = k === 'aud' || k === 'dai'; if (fp.on) { fp.G.set(...(k === 'aud' ? AUD : DAI)); fp.ph = VW[k].ph; if (fp.k < 0.05 || snap) fp.E.copy(fp.G); } if (snap) fp.k = fp.on ? 1 : 0; v.setView(k, snap); }

// ---------------------------------------------------------------- 数字と文
const f1 = x => x.toFixed(1), HOWN = { num: '番号の順に入る', lr: '左の列から順に入る', near: '近い場所に入る（計算）' };
const pace = s => s <= WALK ? '歩いて間に合う' : s <= FAST ? '早歩きで間に合う' : s <= 3 ? '小走りになる' : '走らないと間に合わない';
const c8 = c => c === 8 ? '8カウント' : `8カウント×${c / 8}回`;
function cmpTable() { const B = S.mode === 'move' ? next : null; if (!B) return ''; return `<table class="cmp"><tr><th>${NAME[nowNameOf()]} → ${NAME[nextName]}</th><th>いちばん遠い子</th><th>ぶつかりそう</th></tr>` + ['num', 'lr', 'near'].map(h => { const q = assign(h, from, B), d = Math.max(...walkD(from, B, q)), x = hits(from, B, q).length; return `<tr${h === S.how ? ' class="me"' : ''}><td>${HOWN[h]}</td><td>${f1(d)}m</td><td>${x}組</td></tr>`; }).join('') + '</table>'; }
let fromName = 'block'; const nowNameOf = () => fromName;
function ui() {
  const L = $('resLabel'), B = $('big'), U = $('bigUnit'), s = $('sub'), go = $('goBtn'), busy = st === 'run' || st === 'back'; document.querySelectorAll('.mm').forEach(e => e.style.display = e.dataset.m.split(' ').includes(S.mode) ? '' : 'none');
  const d = Math.max(...dist), sec = S.cnt * 60 / S.bpm, sp = d / sec, st3 = [];
  if (S.mode === 'move') {
    L.textContent = `${NAME[fromName]} → ${NAME[nextName]}：いちばん遠い子が動くのは`; B.textContent = f1(d); U.textContent = 'm';
    s.textContent = `${c8(S.cnt)}（${f1(sec)}秒）で着くには秒速${f1(sp)}m：${pace(sp)}` + (sp > WALK ? `。歩くなら${c8(needC(d, S.bpm))}` : '');
    st3.push(['ぶつかりそうな組', hit.length + '組', hit.length], ['動くきょりの平均', f1(dist.reduce((a, b) => a + b, 0) / N) + 'm', 0], ['歩いて間に合うのは', c8(needC(d, S.bpm)), 0]);
    go.textContent = st === 'run' ? '動いています…' : st === 'done' ? '↺ もどして、もう一度動く' : '▶ 動いてみる'; $('cmpOut').innerHTML = cmpTable();
  } else if (S.mode === 'view') {
    const [a, b] = look(); L.textContent = `「${NAME[nextName]}」：まん中の客席から、顔が見える子は`; B.textContent = a; U.textContent = `人（${N}人のうち）`; s.textContent = `朝礼台の上からは${b}人。${a >= N * 0.95 ? '客席からも、ほとんどの子の顔が見えます' : S.dn ? '前の3分の1の子がひざをついたとき' : '前の子をひざ立ちにすると、どう変わる？'}`;
    st3.push(['客席から顔がかくれる子', N - a + '人', 0], ['朝礼台の上から見える子', b + '人', 0], ['形の大きさ（よこ×たて）', `${f1(span(next, 0))}×${f1(span(next, 1))}m`, 0]);
  } else {
    const g = gap(next); L.textContent = 'となりの子との間は、いちばんせまい所で'; B.textContent = g.toFixed(2); U.textContent = 'm'; s.textContent = `よこ${f1(span(next, 0))}m×たて${f1(span(next, 1))}m・${N}人。` + (g < 0.6 ? '手を広げる動きはむずかしい広さ' : '「真上から」を押すと読めます');
    st3.push(['いちばん遠い子が動く', f1(d) + 'm', 0], ['歩いて間に合うのは', c8(needC(d, S.bpm)), 0], ['ぶつかりそうな組', hit.length + '組', hit.length]);
    $('mojiBtn').textContent = st === 'done' && nextName === 'moji' ? '↺ もどして、もう一度つくる' : '▶ 人文字をつくる'; $('mojiBtn').disabled = busy;
  }
  ['s1', 's2', 's3'].forEach((id, i) => { const e = $(id); if (!e) return; e.textContent = st3[i][1]; e.style.color = st3[i][2] ? '#c5341f' : ''; e.parentElement.querySelector('.k').textContent = st3[i][0]; });
  go.disabled = busy; for (const x of ['goBtn', 'mojiBtn']) $(x).style.opacity = $(x).disabled ? 0.5 : 1; $('tourBtn').textContent = tour ? '■ 通しをとめる' : '🎵 6つの形を通しで見る';
  $('legend').innerHTML = Array.from({ length: S.k }, (_, i) => `<span><i style="background:#${CLS[i].toString(16).padStart(6, '0')}"></i>${i + 1}組</span>`).join('') + (S.mode === 'move' ? '<span><i style="background:#fff;border-radius:50%"></i>次の場所</span><span><i style="background:none;border:2.5px solid #e0201a;border-radius:50%"></i>ぶつかりそう</span>' : S.mode === 'view' && S.gray ? '<span><i style="background:#8d979e"></i>まん中の客席から顔がかくれる子</span>' : '');
  $('resNote').innerHTML = S.mode === 'view' ? '客席は、いちばん前でその場に立って見る高さ（目の高さ1.5m）、朝礼台は台の上に立った高さ（2.6m）です。前の子の頭で顔のまん中がさえぎられたら「かくれる」と数えます。' : '全員が同じカウントで出発し、まっすぐ歩いて、同じカウントで着くとして計算しています。体の中心どうしが50cmより近づいた2人を「ぶつかりそう」と数えます。歩く速さのめやすは秒速1.2mです。';
}
// ---------------------------------------------------------------- 操作
function stopAll() { tour = null; A.stop(); run = back = null; hudOff(); alarm.count = 0; }
function setup(n, snap) { stopAll(); N = n; C.count(N); from = form('block'); fromName = 'block'; from.forEach((p, i) => { Object.assign(C.kids[i], { x: p[0], z: p[1], ry: PI, up: 0, ul: 0 }); C.shirt(i, CLS[cls(i)], true); C.pon(i, PON[cls(i)]); }); kneelNow = []; }
function choose(k) { // 次の形をえらぶ
  stopAll(); if (st === 'done' || st === 'run' || st === 'back') { from = pos(); fromName = st === 'done' ? nextName : fromName; if (st !== 'done') fromName = 'block', from = form('block'), from.forEach((p, i) => { C.kids[i].x = p[0]; C.kids[i].z = p[1]; }); }
  if (k !== 'moji') S.form = k; plan(form(k), k);
  if (S.mode === 'view') { const h = S.how; S.how = 'near'; plan(form(k), k); S.how = h; paintOff(); start(0, null, 1.6); } else { paint(); ui(); }
}
const paintOff = () => { hidden = []; paint(); };
function go() { if (st === 'done') rewind(() => { plan(next, nextName); start(); }); else if (st === 'plan') start(); }
function setMode(m) { stopAll(); S.mode = m; setup(S.k * CLSN); $('mode') && $('mode').querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === m)); st = 'plan'; hidden = []; if (m === 'moji') { const h = S.how; S.how = 'near'; plan(form('moji'), 'moji'); S.how = h; paint(); ui(); camTo('persp'); } else if (m === 'view') { choose(S.form); camTo('aud'); } else { if (S.form === 'block') { S.form = 'circle'; markForm(); } plan(form(S.form), S.form); paint(); ui(); camTo('persp'); } }
function doTour() { if (tour) { stopAll(); from = pos(); st = 'done'; ui(); return; } const list = ['circle', 'vee', 'rings', 'star', 'heart', 'block']; stopAll(); tour = { i: 0 }; const h = S.how; const step = () => { if (!tour) return; if (tour.i >= list.length) { tour = null; ui(); return; } const k = list[tour.i++]; from = pos(); fromName = nextName && st === 'done' ? nextName : fromName; S.form = k; markForm(); plan(form(k), k); pathM.count = 0; paint(); start(S.cnt, () => A.run(0.01, () => {}, { delay: 3.4, done: step })); }; if (st !== 'done') { from = pos(); } S.how = h; step(); }
const markForm = () => $('form') && $('form').querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === S.form));
function pick(id, opts, key, cb) { const r = $(id); if (!r) return; r.innerHTML = opts.map(([k, t]) => `<button type="button" data-k="${k}">${t}</button>`).join(''); const m = () => r.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === String(S[key]))); r.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S[key] = typeof S[key] === 'number' ? +b.dataset.k : b.dataset.k; m(); cb(S[key]); }); m(); }
pick('mode', [['move', '🏃 動き方'], ['view', '👀 客席から'], ['moji', '🔤 人文字']], 'mode', setMode);
pick('form', ['circle', 'vee', 'rings', 'wave', 'cross', 'star', 'heart', 'zig', 'block'].map(k => [k, NAME[k]]), 'form', choose);
pick('how', [['num', '番号の順に入る'], ['lr', '左の列から順に入る'], ['near', '近い場所に入る（計算）']], 'how', () => { const again = () => { plan(form(nextName), nextName); paint(); ui(); }; if (tour) stopAll(); if (st === 'done' || st === 'run') { run = null; rewind(again); } else if (st === 'plan') again(); });
pick('cnt', [[8, '8カウント'], [16, '×2回'], [24, '×3回'], [32, '×4回']], 'cnt', () => { if (st !== 'run') ui(); });
pick('ksize', [1, 2, 3, 4].map(k => [k, `${k * CLSN}人（${k}学級）`]), 'k', () => { setMode(S.mode); });
pick('dn', [[0, '全員立つ'], [1, '前の3分の1がひざをつく']], 'dn', () => { ui(); if (st === 'done') paint(); });
pick('gray', [[1, 'グレーにする'], [0, '色を変えない']], 'gray', () => { ui(); paint(); });
pick('snd', [[0, '音なし'], [1, '🔊 カウントの音']], 'snd', () => { if (S.snd) tone(990, 0.09, { type: 'square', vol: 0.06 }); });
{ const s = $('bpm'), f = () => { S.bpm = +s.value; $('bpmL').textContent = '♩＝' + s.value; if (dist.length && st !== 'run') ui(); }; s.addEventListener('input', f); f(); }
$('goBtn').onclick = go; $('tourBtn').onclick = doTour; $('pngBtn').onclick = savePng;
{ const e = $('moji'); if (Q.get('moji')) S.moji = [...Q.get('moji')].slice(0, 2).join(''); e.value = S.moji; const f = () => { S.moji = e.value.trim(); if (S.mode === 'moji') { setMode('moji'); } }; e.addEventListener('change', f); $('mojiBtn').onclick = () => { if (e.value.trim() !== S.moji) f(); if (st === 'done') rewind(() => start(16)); else if (st === 'plan') start(16); }; }
// 隊形図（だれが、どこから、どこへ）を画像で保存
function savePng() {
  const R = 58, W = Math.max(span(from, 0), span(next, 0)) + 4, D = Math.max(span(from, 1), span(next, 1)) + 4, cw = Math.round(W * R) + 60, ch = Math.round(D * R) + 190, cv = canvas(cw, ch, g => {
    const F = (s, b = 800) => `${b} ${s}px "Hiragino Kaku Gothic ProN","Yu Gothic","Meiryo",sans-serif`, X = x => cw / 2 + x * R, Y = z => 110 + D * R / 2 + z * R; g.fillStyle = '#fff'; g.fillRect(0, 0, cw, ch); g.lineWidth = 1;
    for (let x = -Math.floor(W / 2); x <= W / 2; x++) { g.strokeStyle = x % 5 ? '#e8ebee' : '#b9c2ca'; g.beginPath(); g.moveTo(X(x), Y(-D / 2)); g.lineTo(X(x), Y(D / 2)); g.stroke(); if (x % 5 === 0) { g.fillStyle = '#64707a'; g.font = F(15, 600); g.textAlign = 'center'; g.fillText(x === 0 ? '中心' : Math.abs(x) + 'm', X(x), Y(-D / 2) - 6); } }
    for (let z = -Math.floor(D / 2); z <= D / 2; z++) { g.strokeStyle = z % 5 ? '#e8ebee' : '#b9c2ca'; g.beginPath(); g.moveTo(X(-W / 2), Y(z)); g.lineTo(X(W / 2), Y(z)); g.stroke(); }
    for (let i = 0; i < N; i++) { const a = from[i], b = next[to[i]], c = '#' + CLS[cls(i)].toString(16).padStart(6, '0'); g.strokeStyle = c; g.globalAlpha = 0.5; g.lineWidth = 2.5; g.beginPath(); g.moveTo(X(a[0]), Y(a[1])); g.lineTo(X(b[0]), Y(b[1])); g.stroke(); g.globalAlpha = 1; g.fillStyle = '#fff'; g.beginPath(); g.arc(X(a[0]), Y(a[1]), 7, 0, 7); g.fill(); g.lineWidth = 2; g.stroke(); }
    for (let i = 0; i < N; i++) { const b = next[to[i]]; g.fillStyle = '#' + CLS[cls(i)].toString(16).padStart(6, '0'); g.beginPath(); g.arc(X(b[0]), Y(b[1]), 18, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 2; g.stroke(); g.fillStyle = cls(i) === 2 ? '#2b2b2b' : '#fff'; g.font = F(17); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(i % CLSN + 1, X(b[0]), Y(b[1]) + 1); g.textBaseline = 'alphabetic'; }
    g.textAlign = 'left'; g.fillStyle = '#17262b'; g.font = F(30); g.fillText(`隊形図　${NAME[fromName]} → ${NAME[nextName]}（${N}人・${HOWN[S.mode === 'move' ? S.how : 'near']}）`, 26, 44); g.font = F(18, 600); g.fillStyle = '#4b5860'; g.fillText(`白い丸＝いまの場所　数字の丸＝次の場所（色は組、数字は組の中の番号）　1目もり1m　いちばん遠い子 ${f1(Math.max(...dist))}m`, 26, 74); g.textAlign = 'center'; g.font = F(24); g.fillStyle = '#17262b'; g.fillText('▼ 客席の側 ▼', cw / 2, ch - 42); g.font = F(15, 600); g.fillStyle = '#7a868e'; g.fillText('シミュラボ「隊形移動3D」shimulabo.com/sims/taikei-3d/', cw / 2, ch - 14);
  });
  cv.toBlob(b => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = `taikei_${fromName}_${nextName}_${N}.png`; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); });
  window.__png = cv;
}
setMode(S.mode); { const b = document.querySelector('#camRow button.on'); camTo(S.mode === 'view' ? 'aud' : S.mode === 'moji' ? 'persp' : 'persp', true); }
window.__tk = { S, FORMS, assign, hits, walkD, needC, seen, kneel, AUD, DAI, get st() { return st; }, get next() { return next; }, get from() { return from; }, get dist() { return dist; }, get hit() { return hit; }, gap, span, C };
