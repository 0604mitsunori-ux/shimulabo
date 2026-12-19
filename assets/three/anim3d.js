// シミュラボ 3Dシリーズ：動きの共通部品（2026-12-19〜。授業向け3Dの中学生向け20本から使う）
// 使い方: import { animator, ease, pop, burst, arrow, line, trail, sprite, tone } from '../../assets/three/anim3d.js';
//   const A = animator(v);                       // v は createView の戻り値
//   A.run(1.2, k => { mesh.position.x = k * 5; }, { e: ease.back, delay: 0.3, done: () => {...} });
//   A.to(mesh.position, { y: 3 }, 0.8);  A.seq([[0.5, k => ...], [1, k => ...]]);  A.stop();  // stop は全部止める
import { THREE } from './sim3d.js';

export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const ease = {
  lin: t => t,
  io: t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
  out: t => 1 - Math.pow(1 - t, 3),
  in: t => t * t * t,
  back: t => { const c = 1.70158; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
  bounce: t => { const n = 7.5625, d = 2.75; if (t < 1 / d) return n * t * t; if (t < 2 / d) return n * (t -= 1.5 / d) * t + 0.75; if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + 0.9375; return n * (t -= 2.625 / d) * t + 0.984375; },
  elastic: t => t === 0 || t === 1 ? t : Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * (2 * Math.PI / 3)) + 1,
};

export function animator(v) {
  let items = [], gen = 0;
  v.onFrame((t, dt) => {
    const cur = items; items = [];
    for (const it of cur) {
      if (it.gen !== gen) continue;
      it.t += dt;
      if (it.t < 0) { items.push(it); continue; }
      const k = it.dur <= 0 ? 1 : Math.min(1, it.t / it.dur);
      it.fn(it.e(k), k);
      if (k < 1) items.push(it); else if (it.done) it.done();
    }
  });
  const A = {
    run(dur, fn, { e = ease.io, delay = 0, done } = {}) { items.push({ t: -delay, dur, fn, e, done, gen }); return A; },
    to(obj, props, dur, o) { let from = null; return A.run(dur, k => { if (!from) { from = {}; for (const p in props) from[p] = obj[p]; } for (const p in props) obj[p] = from[p] + (props[p] - from[p]) * k; }, o); },
    wait(sec, done) { return A.run(sec, () => {}, { e: ease.lin, done }); },
    seq(steps) { let i = 0; const next = () => { if (i >= steps.length) return; const [d, f, o = {}] = steps[i++]; A.run(d, f || (() => {}), { ...o, done: () => { if (o.done) o.done(); next(); } }); }; next(); return A; },
    stop() { gen++; items = []; },
    get busy() { return items.length > 0; },
  };
  return A;
}

// ぽんっと出す（0→1にふくらむ）
export function pop(A, obj, dur = 0.5, delay = 0, to = 1) { obj.scale.setScalar(0.0001); obj.visible = true; A.run(dur, k => obj.scale.setScalar(Math.max(0.0001, k * to)), { e: ease.back, delay }); }
// 文字の板（sprite）をぽんっと出す
export function popS(A, s, dur = 0.35, delay = 0) { const r = s.userData.ratio, z = s.userData.size; s.visible = true; s.scale.set(0.0001, 0.0001, 1); A.run(dur, k => { const q = Math.max(0.0001, k) * z; s.scale.set(q * r, q, 1); }, { e: ease.back, delay }); }
// 数字を数え上げる
export function countUp(A, el, from, to, dur = 0.8, fmt = x => Math.round(x).toLocaleString()) { A.run(dur, k => { el.textContent = fmt(from + (to - from) * k); }, { e: ease.out }); }

// 紙ふぶき（できた！のとき）
const BURSTS = new WeakMap();
export function burst(v, pos, { n = 60, colors = [0xf5c84c, 0xe2574c, 0x3f9d5a, 0x3f8fd8, 0xffffff], size = 0.18, speed = 5, life = 1.6 } = {}) {
  let list = BURSTS.get(v);
  if (!list) {
    list = []; BURSTS.set(v, list);
    v.onFrame((t, dt) => {
      for (let i = list.length - 1; i >= 0; i--) {
        const b = list[i]; b.age += dt; const p = b.geo.attributes.position;
        for (let j = 0; j < b.n; j++) { b.vel[j * 3 + 1] -= 9 * dt; p.array[j * 3] += b.vel[j * 3] * dt; p.array[j * 3 + 1] += b.vel[j * 3 + 1] * dt; p.array[j * 3 + 2] += b.vel[j * 3 + 2] * dt; }
        p.needsUpdate = true; b.pts.material.opacity = Math.max(0, 1 - b.age / b.life);
        if (b.age >= b.life) { v.scene.remove(b.pts); b.geo.dispose(); b.pts.material.dispose(); list.splice(i, 1); }
      }
    });
  }
  const P = new Float32Array(n * 3), C = new Float32Array(n * 3), vel = new Float32Array(n * 3), c = new THREE.Color();
  for (let j = 0; j < n; j++) {
    P[j * 3] = pos[0]; P[j * 3 + 1] = pos[1]; P[j * 3 + 2] = pos[2];
    const a = Math.random() * Math.PI * 2, u = Math.random() * 0.9 + 0.1, s = speed * (0.4 + Math.random() * 0.6);
    vel[j * 3] = Math.cos(a) * u * s; vel[j * 3 + 1] = (0.6 + Math.random() * 0.7) * s; vel[j * 3 + 2] = Math.sin(a) * u * s;
    c.setHex(colors[j % colors.length]); C[j * 3] = c.r; C[j * 3 + 1] = c.g; C[j * 3 + 2] = c.b;
  }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(P, 3)); geo.setAttribute('color', new THREE.BufferAttribute(C, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ size, vertexColors: true, transparent: true, depthWrite: false })); pts.frustumCulled = false;
  v.scene.add(pts); list.push({ pts, geo, vel, n, age: 0, life });
}

// 線（points: [[x,y,z],...] か Vector3 の配列）
export function line(points, color = 0x22262b, { dashed = false, loop = false, opacity = 1 } = {}) {
  const pts = points.map(p => Array.isArray(p) ? new THREE.Vector3(...p) : p);
  const geo = new THREE.BufferGeometry().setFromPoints(pts);
  const m = dashed ? new THREE.LineDashedMaterial({ color, dashSize: 0.25, gapSize: 0.18, transparent: opacity < 1, opacity }) : new THREE.LineBasicMaterial({ color, transparent: opacity < 1, opacity });
  const l = loop ? new THREE.LineLoop(geo, m) : new THREE.Line(geo, m);
  if (dashed) l.computeLineDistances();
  l.set = ps => { geo.setFromPoints(ps.map(p => Array.isArray(p) ? new THREE.Vector3(...p) : p)); if (dashed) l.computeLineDistances(); };
  return l;
}

// 太い矢印（set(from, to) で向きと長さを変える。grow(k) で根元からのびる）
export function arrow(color = 0xd6352b, r = 0.08) {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color, roughness: 0.6 });
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 12), m), head = new THREE.Mesh(new THREE.ConeGeometry(r * 2.6, r * 6, 16), m);
  g.add(shaft, head);
  const a = new THREE.Vector3(), b = new THREE.Vector3(), d = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  let k = 1;
  const upd = () => {
    d.subVectors(b, a); const full = d.length(), len = Math.max(0.0001, full * k), hl = Math.min(r * 6, len * 0.6);
    g.position.copy(a); if (full > 1e-6) g.quaternion.setFromUnitVectors(up, d.clone().normalize());
    shaft.scale.set(1, Math.max(0.0001, len - hl), 1); shaft.position.y = (len - hl) / 2; head.scale.setScalar(hl / (r * 6)); head.position.y = len - hl / 2;
  };
  g.set = (p, q) => { a.set(...(Array.isArray(p) ? p : p.toArray())); b.set(...(Array.isArray(q) ? q : q.toArray())); upd(); return g; };
  g.grow = kk => { k = clamp(kk); g.visible = k > 0.001; upd(); return g; };
  g.mat = m;
  return g;
}

// 動いたあとに残る線（push で点を足す）
export function trail(color = 0xd6352b, max = 600) {
  const geo = new THREE.BufferGeometry(), arr = new Float32Array(max * 3); geo.setAttribute('position', new THREE.BufferAttribute(arr, 3)); geo.setDrawRange(0, 0);
  const l = new THREE.Line(geo, new THREE.LineBasicMaterial({ color })); l.frustumCulled = false; let n = 0;
  l.push = (x, y, z) => { if (n >= max) return; arr[n * 3] = x; arr[n * 3 + 1] = y; arr[n * 3 + 2] = z; n++; geo.setDrawRange(0, n); geo.attributes.position.needsUpdate = true; };
  l.clear = () => { n = 0; geo.setDrawRange(0, 0); };
  return l;
}

// 文字の板（いつもカメラの方を向く）。たくさんの数字を場面の中に置くときに使う
export function sprite(text, { color = '#22262b', bg = null, size = 1, font = 'bold 64px "Noto Sans JP", system-ui, sans-serif', pad = 18 } = {}) {
  const cv = document.createElement('canvas'), cx = cv.getContext('2d'); cx.font = font;
  const w = Math.ceil(cx.measureText(text).width) + pad * 2, h = 64 + pad * 2; cv.width = w; cv.height = h;
  const c2 = cv.getContext('2d'); c2.font = font; c2.textBaseline = 'middle'; c2.textAlign = 'center';
  if (bg) { c2.fillStyle = bg; const r = 18; c2.beginPath(); c2.moveTo(r, 0); c2.arcTo(w, 0, w, h, r); c2.arcTo(w, h, 0, h, r); c2.arcTo(0, h, 0, 0, r); c2.arcTo(0, 0, w, 0, r); c2.fill(); }
  c2.fillStyle = color; c2.fillText(text, w / 2, h / 2 + 3);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
  s.scale.set(size * w / h, size, 1); s.userData.ratio = w / h; s.userData.size = size;
  return s;
}

// 音（音楽のページと、できた！の合図）。はじめて鳴らすのは、ボタンをおしたあとだけ
let AC = null;
export function tone(freq, dur = 0.4, { type = 'triangle', vol = 0.18, when = 0 } = {}) {
  try {
    AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume();
    const o = AC.createOscillator(), g = AC.createGain(), t0 = AC.currentTime + when;
    o.type = type; o.frequency.value = freq; g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(vol, t0 + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g); g.connect(AC.destination); o.start(t0); o.stop(t0 + dur + 0.05);
  } catch (e) { /* 音が出せない端末では何もしない */ }
}
