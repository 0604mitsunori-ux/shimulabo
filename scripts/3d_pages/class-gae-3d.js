import { THREE, createView } from '../../assets/three/sim3d.js';
import { animator, ease, clamp, lerp, burst } from '../../assets/three/anim3d.js';
import { stage, crowd, merge, T, M, VC, bx, tube, canvas, tex, wood, textSprite } from '../../assets/three/people3d.js';
const $ = id => document.getElementById(id), PI = Math.PI, Q = new URLSearchParams(location.search);

/*CORE*/
const SIZES = [[70, 2], [105, 3], [140, 4], [160, 5]];
const BANDS = [200, 260, 320, 380], bandOf = s => BANDS.filter(b => s >= b).length;
const rng = s => () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
// 学年を1つ作る：5教科の合計点（500点満点）、離したい2人、ピアノがひける子。点の高い順にならべて返す
function mkGrade(seed, n, K, pairs) {
  const r = rng(seed * 7919 + 13); for (let i = 0; i < 9; i++) r();
  const g = () => Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(2 * Math.PI * r());
  const sc = Array.from({ length: n }, () => Math.max(45, Math.min(492, Math.round(300 + 80 * g())))).sort((a, b) => b - a);
  const idx = sc.map((_, i) => i); for (let i = n - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [idx[i], idx[j]] = [idx[j], idx[i]]; }
  const pr = Array.from({ length: pairs }, (_, i) => [idx[i * 2], idx[i * 2 + 1]]), piano = idx.slice(-(K + 1));
  return { sc, pr, piano: new Set(piano), n, K };
}
function assign(how, G, r) {
  const { n, K } = G, a = new Array(n);
  if (how === 'cut') { let i = 0; for (let k = 0; k < K; k++) { const m = Math.floor(n / K) + (k < n % K ? 1 : 0); for (let j = 0; j < m; j++) a[i++] = k; } }
  else if (how === 'lot') { const p = a.fill(0).map((_, i) => i % K); for (let i = n - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } return p; }
  else for (let i = 0; i < n; i++) { const q = Math.floor(i / K), c = i % K; a[i] = how === 'snake' && q % 2 ? K - 1 - c : c; }
  return a;
}
const means = (G, a) => { const s = Array(G.K).fill(0), c = Array(G.K).fill(0); a.forEach((k, i) => { s[k] += G.sc[i]; c[k]++; }); return s.map((x, k) => x / c[k]); };
const gapOf = m => Math.max(...m) - Math.min(...m);
const badPairs = (G, a) => G.pr.filter(([x, y]) => a[x] === a[y]);
const pianoCount = (G, a) => { const c = Array(G.K).fill(0); for (const i of G.piano) c[a[i]]++; return c; };
const cost = (G, a) => badPairs(G, a).length + pianoCount(G, a).filter(x => !x).length;
// 条件に合わない所を、1回の入れかえで減らす。near=true なら点がいちばん近い子、false なら点を見ないで選ぶ
function fixOne(G, a, near, r) {
  const c0 = cost(G, a); if (!c0) return null; const pc = pianoCount(G, a), miss = pc.findIndex(x => !x), bp = badPairs(G, a);
  const movers = bp.length ? bp[0] : [...G.piano].filter(i => pc[a[i]] > 1), c = [];
  for (const m of movers) for (let j = 0; j < G.n; j++) { if (a[j] === a[m] || (!bp.length && a[j] !== miss)) continue; const b = a.slice(); [b[m], b[j]] = [b[j], b[m]]; if (cost(G, b) < c0) c.push([m, j, Math.abs(G.sc[m] - G.sc[j])]); }
  if (!c.length) return null; if (near) c.sort((x, y) => x[2] - y[2]); return near ? c[0] : c[Math.floor(r() * c.length)];
}
// 条件をくずさずに、平均の差がいちばん小さくなる入れかえを1回さがす
function evenOne(G, a) {
  const c0 = cost(G, a), m = means(G, a), g0 = gapOf(m), hi = m.indexOf(Math.max(...m)), lo = m.indexOf(Math.min(...m)), nk = Array(G.K).fill(0); a.forEach(k => nk[k]++); let best = null;
  for (let i = 0; i < G.n; i++) if (a[i] === hi || a[i] === lo) for (let j = 0; j < G.n; j++) { if (a[j] === a[i] || G.sc[i] === G.sc[j]) continue; if (a[i] === lo && a[j] === hi) continue; const d = G.sc[j] - G.sc[i], q = m.slice(); q[a[i]] += d / nk[a[i]]; q[a[j]] -= d / nk[a[j]]; const g = gapOf(q); if (g < g0 - 1e-6 && (!best || g < best[2])) { const b = a.slice(); [b[i], b[j]] = [b[j], b[i]]; if (cost(G, b) <= c0) best = [i, j, g]; } }
  return best;
}
function lots(G, r, times = 1000) { const o = []; for (let i = 0; i < times; i++) o.push(gapOf(means(G, assign('lot', G, r)))); return o.sort((a, b) => a - b); }
/*END*/

// ---------------------------------------------------------------- 舞台（体育館）
const S = { how: 'snake', size: 1, pairs: 6, near: 'near', seed: 3 };
{ const h = Q.get('how'); if (['lot', 'cut', 'straight', 'snake'].includes(h)) S.how = h; const k = +Q.get('k'); if (k >= 2 && k <= 5) S.size = k - 2; if (Q.get('near') === 'any') S.near = 'any'; }
const VW = { persp: { tgt: [0, 0.2, 2.9], dist: 20, th: 0, ph: 0.6 }, top: { tgt: [0, 0, 2.6], dist: 21, th: 0, ph: 1.45 }, low: { tgt: [0, 0.9, 4.6], dist: 10, th: 0.42, ph: 0.2 } };
const v = createView($('view'), { views: VW, camRow: '#camRow', bg: 0xe9ebe8, minDist: 4, maxDist: 60, near: 0.1, far: 200 });
const { scene } = v, A = animator(v); stage(v, { size: 14, power: 2.6 });
const add = (g, m, x = 0, y = 0, z = 0, cast = false) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; scene.add(o); return o; };
const FW = 26, FD = 19.5, FZ = 0.75;
add(bx(FW, 0.2, FD), [0, 1, 2, 3, 4, 5].map(i => i === 2 ? M(0xffffff, { map: tex(wood([222, 176, 116], 12), [2.6, 1.4]), roughness: 0.38, envMapIntensity: 0.9 }) : M(0xb88a55)), 0, -0.1, FZ);
{ const wz = FZ - FD / 2; add(bx(FW, 3.6, 0.15), M(0xefe6d3), 0, 1.7, wz - 0.07); add(bx(FW, 0.9, 0.05), M(0xc99f68), 0, 0.45, wz + 0.02);   // かべと腰板
  const st = []; for (let i = 0; i < 26; i++) st.push([new THREE.CylinderGeometry(0.17, 0.17, 2.5, 12), i % 2 ? 0x8c2b33 : 0x9d343c, T(-4.2 + i * 0.336, 2.05, wz + 0.1, 0, 0, 0, 1, 1, 0.55)]); st.push([bx(9.2, 0.45, 0.4), 0x7a232b, T(0, 3.2, wz + 0.16)]); st.push([bx(9.6, 0.8, 0.5), 0xb98650, T(0, 0.4, wz + 0.2)]); const o = add(merge(st), VC({ roughness: 0.9 }), 0, 0, 0, true); o.castShadow = false;
  for (const x of [-9, 9]) { add(bx(3.4, 1.5, 0.04), new THREE.MeshBasicMaterial({ color: 0xdfeffa }), x, 2.35, wz + 0.02); for (let i = -1; i <= 1; i++) add(bx(0.06, 1.5, 0.06), M(0xffffff), x + i * 1.1, 2.35, wz + 0.04); } }

const C = crowd(scene, 160, { seed: 21 }), COL = [0xf6dd7c, 0xa3d69a, 0x45b3a4, 0x2a7ea6, 0x274a7d];
const CLS = [0xe86a5b, 0x3f8fd8, 0x3f9d5a, 0xe0a030, 0x8a63c0], LW = 0.6, ZW = LW * 5 + 0.3, GAP = 0.85, ZF = 8.3, ZB = 0.75, DZ = 0.5;
let G = null, a = [], run = null, log = [], swaps = 0, phase = 0, busy = false; const zones = new THREE.Group(); scene.add(zones);
const zx = k => (k - (G.K - 1) / 2) * (ZW + GAP), waitPos = i => { const w = G.K === 2 ? 18 : 24, r = Math.floor(i / w), rows = Math.ceil(G.n / w), m = r === rows - 1 ? G.n - r * w : w; return [(i % w - (m - 1) / 2) * 0.62, -1.5 - r * 0.64]; };
const pil = [], arcs = new THREE.Group(); scene.add(arcs);
const notes = Array.from({ length: 6 }, () => { const s = textSprite('♪', { h: 0.42, color: '#fff', bg: '#d8456a', radius: 0.9, pad: 0.3 }); s.visible = false; scene.add(s); return s; });
const links = Array.from({ length: 10 }, () => { const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: 0xe0301e, toneMapped: false })); m.visible = false; arcs.add(m); return m; });

function floorText(s, x, z, h, color, bg) { const o = textSprite(s, { flat: true, h, color, bg: bg || null }); o.rotation.x = -PI / 2; o.position.set(x, 0.022, z); zones.add(o); return o; }
function arrow(pts, color) { const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], 0, p[1])), false, 'catmullrom', 0.1), g = new THREE.TubeGeometry(c, 80, 0.055, 8); g.applyMatrix4(T(0, 0.02, 0, 0, 0, 0, 1, 0.3, 1)); const m = new THREE.MeshBasicMaterial({ color, toneMapped: false }), o = new THREE.Mesh(g, m), e = pts[pts.length - 1], d = pts[pts.length - 2]; zones.add(o); const h = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.42, 3), m), an = Math.atan2(e[0] - d[0], e[1] - d[1]); h.rotation.set(PI / 2, 0, -an, 'YXZ'); h.rotation.set(0, 0, 0); h.quaternion.setFromEuler(new THREE.Euler(PI / 2, an, 0, 'YXZ')); h.scale.z = 0.25; h.position.set(e[0], 0.03, e[1]); zones.add(h); }
function buildZones() {
  for (let i = zones.children.length - 1; i >= 0; i--) { const o = zones.children[i]; zones.remove(o); o.geometry && o.geometry.dispose(); } pil.length = 0; const K = G.K;
  for (let k = 0; k < K; k++) {
    const x = zx(k), g = new THREE.Mesh(new THREE.PlaneGeometry(ZW, ZF - ZB + 0.5), new THREE.MeshStandardMaterial({ color: CLS[k], transparent: true, opacity: 0.2, roughness: 0.6, depthWrite: false })); g.rotation.x = -PI / 2; g.position.set(x, 0.011, (ZF + ZB) / 2); g.receiveShadow = true; zones.add(g);
    for (let b = 0; b < 5; b++) { const c = new THREE.Mesh(new THREE.PlaneGeometry(LW - 0.05, 0.3), new THREE.MeshStandardMaterial({ color: COL[b], roughness: 0.6 })); c.rotation.x = -PI / 2; c.position.set(x + (b - 2) * LW, 0.016, ZF + 0.42); zones.add(c); }
    floorText((k + 1) + '組', x, ZF + 1.0, 0.72, '#fff', '#' + CLS[k].toString(16).padStart(6, '0'));
    const p = new THREE.Mesh(bx(1.5, 1, 0.9), M(CLS[k], { roughness: 0.5 })); p.castShadow = p.receiveShadow = true; p.position.set(x, 0.5, -2.6); p.visible = false; zones.add(p); const t = textSprite('', { h: 0.62 + K * 0.05 }); t.visible = false; zones.add(t); pil.push({ p, t, h: 0.001, g: 0.001, x });
  }
  const w = K * ZW + (K - 1) * GAP, pl = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.5, 1.5), new THREE.MeshBasicMaterial({ color: 0x17262b, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false })); pl.rotation.x = -PI / 2; pl.position.set(0, 2, -2.6); pl.visible = false; zones.add(pl); pil.plane = pl;
  const x0 = zx(0), x1 = zx(K - 1);
  if (S.how === 'snake') arrow([[x0 - 1, 0.05], [0, 0.05], [x1 + 0.9, 0.05], [x1 + 1.25, 0.24], [x1 + 0.9, 0.43], [0, 0.43], [x0 - 0.9, 0.43]], 0xd2452e);
  if (S.how === 'straight') { arrow([[x0 - 1, 0.0], [0, 0.0], [x1 + 1, 0.0]], 0xd2452e); arrow([[x0 - 1, 0.45], [0, 0.45], [x1 + 1, 0.45]], 0xd2452e); }
  VW.persp.dist = [20, 20.5, 23.5, 28][K - 2]; VW.top.dist = [20.5, 21, 25, 30][K - 2]; VW.low.dist = [9, 11, 14, 17][K - 2];
}
// 組の中のならび：点数の帯ごとに1列。手前から奥へ
function targets(asg) {
  const cnt = Array.from({ length: G.K }, () => [0, 0, 0, 0, 0]), o = [], len = Array.from({ length: G.K }, () => [0, 0, 0, 0, 0]);
  asg.forEach((k, i) => len[k][bandOf(G.sc[i])]++); const mx = Math.max(1, ...len.flat()), dz = Math.min(DZ, (ZF - ZB) / mx);
  asg.forEach((k, i) => { const b = bandOf(G.sc[i]), r = cnt[k][b]++; o[i] = [zx(k) + (b - 2) * LW, ZF - r * dz]; }); return o;
}
const mv = C.kids.map(() => null);
function go(i, x, z, t0, sp) { const k = C.kids[i], d = Math.hypot(x - k.x, z - k.z); if (d < 0.01) return; mv[i] = { fx: k.x, fz: k.z, x, z, t: -t0, dur: clamp(d / sp, 0.35, 2.4) }; }
v.onFrame((t, dt) => {
  for (let i = 0; i < G.n; i++) {
    const m = mv[i], k = C.kids[i]; let ry = PI, w = 0;
    if (m) { m.t += dt; if (m.t >= 0) { const q = Math.min(1, m.t / m.dur), e = q < 0.5 ? 2 * q * q : 1 - 2 * (1 - q) * (1 - q); k.x = lerp(m.fx, m.x, e); k.z = lerp(m.fz, m.z, e); w = q < 1 ? 1 : 0; ry = Math.atan2(-(m.x - m.fx), -(m.z - m.fz)); if (q >= 1) { mv[i] = null; ry = PI; } } }
    k.mv += (w - k.mv) * Math.min(1, dt * 10); let d = ry - k.ry; d = Math.atan2(Math.sin(d), Math.cos(d)); k.ry += d * Math.min(1, dt * 9);
  }
  C.place(t);
  let n = 0; for (const i of G.piano) { const s = notes[n++], k = C.kids[i]; s.visible = true; s.position.set(k.x, 1.4 * k.h + 0.28 + Math.sin(t * 2 + i) * 0.02, k.z); } for (; n < notes.length; n++) notes[n].visible = false;
  for (const q of pil) { q.h += (q.g - q.h) * Math.min(1, dt * 6); q.p.scale.y = Math.max(0.001, q.h); q.p.position.y = q.h / 2; q.t.position.set(q.x, q.h + 0.55, -2.6); }
  arcs.visible = !mv.some(Boolean);
});

function showLinks() {
  const b = badPairs(G, a), P = targets(a); links.forEach((m, j) => { const p = phase > 0 && b[j]; m.visible = !!p; if (!p) return; const [x, y] = p, A0 = P[x], B0 = P[y], h = 1.62, d = Math.hypot(A0[0] - B0[0], A0[1] - B0[1]); m.geometry.dispose(); m.geometry = tube([[A0[0], h, A0[1]], [(A0[0] + B0[0]) / 2, h + 0.35 + d * 0.16, (A0[1] + B0[1]) / 2], [B0[0], h, B0[1]]], 0.045, 24, 8); });
}
const f1 = x => x.toFixed(1), NAME = { lot: 'くじ引き', cut: '点数の順に区切る', straight: '1組から順に配る', snake: '蛇行配分' };
function refresh() {
  const on = phase > 0; pil.forEach((q, k) => { q.p.visible = q.t.visible = on; });
  pil.plane.visible = on; const L = $('resLabel'), H = $('hudMsg');
  if (!on) { L.textContent = `「${NAME[S.how]}」で分けると、平均点の差は`; $('big').textContent = '？'; $('bigUnit').textContent = ''; $('sub').textContent = '「分ける」をおすと、点の高い子から順に歩いて組に分かれます'; H.style.display = 'none'; }
  else {
    const m = means(G, a), all = G.sc.reduce((p, c) => p + c, 0) / G.n; pil.forEach((q, k) => { const d = m[k] - all; q.g = Math.max(0.05, 2 + d * 0.02); q.t.userData.set(`平均 ${f1(m[k])}点`, {}); });
    L.textContent = 'いちばん高い組と低い組の、平均点の差は'; $('big').textContent = f1(gapOf(m)); $('bigUnit').textContent = '点'; $('sub').textContent = m.map((x, k) => `${k + 1}組 ${f1(x)}点`).join('　');
  }
  const b = on ? badPairs(G, a).length : null, pz = on ? pianoCount(G, a).filter(x => !x).length : null;
  const st = [['s1', '離したい2人が同じ組', on ? b + '組' : '—', b], ['s2', 'ピアノがひける子がいない組', on ? pz + 'クラス' : '—', pz], ['s3', '入れかえた回数', on ? swaps + '回' : '—', 0]];
  for (const [id, k, x, bad] of st) { const e = $(id); if (!e) continue; e.textContent = x; e.style.color = bad ? '#c5341f' : ''; e.parentElement.querySelector('.k').textContent = k; }
  $('fixBtn').disabled = busy || !on || !(b + pz); $('evenBtn').disabled = busy || !on || !!(b + pz) || gapOf(means(G, a)) < 0.5 || !evenOne(G, a); $('goBtn').disabled = busy; $('goBtn').textContent = on ? '↺ ならびなおして、もう一度' : '👟 分ける'; for (const x of ['fixBtn', 'evenBtn', 'goBtn']) $(x).style.opacity = $(x).disabled ? 0.45 : 1;
  const N = $('resNote'); N.innerHTML = log.length ? '<b>平均点の差の変わり方</b><br>' + log.map(([k, x]) => `${k} <b>${f1(x)}点</b>`).join(' → ') : '点数・名前・人間関係は、この3Dのために作った数字です。実在の学校のものではありません。';
  $('lotRow').style.display = S.how === 'lot' ? '' : 'none'; showLinks();
}
function msg(s) { const H = $('hudMsg'); if (!s && phase) s = `平均点の差 <b>${f1(gapOf(means(G, a)))}点</b>`; H.style.display = s ? '' : 'none'; H.innerHTML = s; }
function reset(seed, snap) {
  if (seed) S.seed = seed; A.stop(); busy = false; phase = 0; swaps = 0; log = []; mv.fill(null); const [n, K] = SIZES[S.size]; G = mkGrade(S.seed, n, K, S.pairs); a = []; C.count(n); buildZones(); $('lotOut').innerHTML = '';
  for (let i = 0; i < n; i++) { const [x, z] = waitPos(i); C.shirt(i, COL[bandOf(G.sc[i])], snap); if (snap) Object.assign(C.kids[i], { x, z, ry: PI }); else go(i, x, z, 0, 9); }
  links.forEach(m => m.visible = false); refresh(); const cur = document.querySelector('#camRow button.on'); v.setView(cur ? cur.dataset.v : 'persp', snap);
}
let lotR = rng(20261224);
function split() {
  if (phase) { reset(); return; }
  a = assign(S.how, G, lotR); const P = targets(a), K = G.K, slow = S.how === 'snake' || S.how === 'straight' ? 3 * K : 0; let t = 0, end = 0;
  for (let i = 0; i < G.n; i++) { const st = t; go(i, P[i][0], P[i][1], st, 5.2); if (mv[i]) end = Math.max(end, st + mv[i].dur); if (i < slow) { const q = Math.floor(i / K), turn = S.how === 'snake' && q % 2 && i % K === 0, back = S.how === 'snake' && q && q % 2 === 0 && i % K === 0; A.run(0.01, () => {}, { delay: st, done: () => msg(`<b>${i + 1}位 → ${a[i] + 1}組</b>${turn || back ? '（折り返す）' : ''}`) }); } t += i < slow ? 0.42 : S.how === 'lot' ? 0.02 : 0.035; }
  busy = true; $('big').textContent = '…'; $('resLabel').textContent = '分けています'; $('sub').textContent = ''; $('goBtn').disabled = $('fixBtn').disabled = $('evenBtn').disabled = true;
  A.run(0.01, () => {}, { delay: t, done: () => msg('') }); A.run(0.01, () => {}, { delay: end + 0.1, done: () => { busy = false; phase = 1; log = [[NAME[S.how], gapOf(means(G, a))]]; refresh(); msg(''); } });
}
function swapLoop(next, name, max) {
  busy = true; let c = 0; const one = () => {
    const s = c < max ? next() : null; if (!s) { busy = false; msg(''); log.push([name, gapOf(means(G, a))]); refresh(); if (!cost(G, a) && gapOf(means(G, a)) < 1) burst(v, new THREE.Vector3(0, 3, 3), { n: 90 }); return; }
    const [i, j] = s, ci = a[i], cj = a[j]; [a[i], a[j]] = [cj, ci]; swaps++; c++; msg(`<b>${ci + 1}組</b>の${G.sc[i]}点の子 ⇄ <b>${cj + 1}組</b>の${G.sc[j]}点の子`); const P = targets(a); for (let q = 0; q < G.n; q++) go(q, P[q][0], P[q][1], 0, q === i || q === j ? 6 : 1.4); refresh(); A.run(0.01, () => {}, { delay: 1.5, done: one });
  }; one();
}
let anyR = rng(77);
const fix = () => swapLoop(() => fixOne(G, a, S.near === 'near', anyR), '条件に合わせたあと', 30), even = () => swapLoop(() => gapOf(means(G, a)) < 0.5 ? null : evenOne(G, a), 'そろえ直したあと', 6);
function lot1000() {
  const o = lots(G, lotR), q = p => o[Math.floor(o.length * p)], w = 5, bins = Array(14).fill(0); o.forEach(x => bins[Math.min(13, Math.floor(x / w))]++); const mx = Math.max(...bins);
  $('lotOut').innerHTML = `<p style="margin:8px 0 6px;font-size:14px;line-height:1.7"><b>くじ引きを1000回くり返すと</b>、平均点の差は、まん中の回で <b>${f1(q(0.5))}点</b>、いちばん大きい回で <b>${f1(o[999])}点</b>。差が5点より小さかったのは <b>1000回のうち${o.filter(x => x < 5).length}回</b>でした。</p><div style="display:flex;align-items:flex-end;gap:2px;height:90px;border-bottom:1px solid var(--line)">${bins.map(b => `<div title="${b}回" style="flex:1;height:${Math.max(1, b / mx * 86)}px;background:var(--teal);border-radius:3px 3px 0 0"></div>`).join('')}</div><div style="display:flex;justify-content:space-between;font-size:11.5px;color:var(--ink-2)"><span>0点</span><span>平均点の差（5点きざみ）</span><span>65点〜</span></div>`;
}
function pick(id, opts, key, cb) { const r = $(id); if (!r) return; r.innerHTML = opts.map(([k, t]) => `<button type="button" data-k="${k}">${t}</button>`).join(''); const m = () => r.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === String(S[key]))); r.addEventListener('click', e => { const b = e.target.closest('button'); if (!b || busy) return; S[key] = typeof S[key] === 'number' ? +b.dataset.k : b.dataset.k; m(); cb(); }); m(); }
pick('how', [['snake', '蛇行配分（S字）'], ['straight', '1組から順に配る'], ['lot', 'くじ引き'], ['cut', '点数の順に区切る']], 'how', () => reset());
pick('gsize', SIZES.map(([n, k], i) => [i, `${n}人・${k}クラス`]), 'size', () => { reset(0, true); v.setView('persp'); });
pick('near', [['near', '点が近い子を選ぶ'], ['any', '点を見ないで選ぶ']], 'near', () => {});
{ const s = $('pairs'); const f = () => { $('pairsL').textContent = s.value + '組'; S.pairs = +s.value; }; s.addEventListener('input', f); s.addEventListener('change', () => { if (!busy) reset(); }); f(); }
$('goBtn').onclick = split; $('fixBtn').onclick = fix; $('evenBtn').onclick = even; $('lotBtn').onclick = lot1000; $('newBtn').onclick = () => { if (!busy) reset(S.seed + 1); };
$('legend').innerHTML = ['〜199点', '200〜259点', '260〜319点', '320〜379点', '380点〜'].map((t, i) => `<span><i style="background:#${COL[i].toString(16).padStart(6, '0')}"></i>${t}</span>`).join('') + '<span><i style="background:#e0301e;height:4px;border:0;vertical-align:4px"></i>離したい2人が同じ組</span><span><b style="color:#d8456a">♪</b> ピアノがひける子</span>';
reset(0, true); v.setView('persp', true);
window.__cg = { S, get G() { return G; }, get a() { return a; }, means, gapOf, cost, get log() { return log; }, get busy() { return busy; } };
