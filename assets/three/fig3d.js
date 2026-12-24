// シミュラボ 解説の中の3D図解（2026-12-24〜）。1ページに何枚置いても WebGL の描画機は1つだけ（スマホで重くならない）
// 使い方（sims/<slug>/figs.js）:
//   import { THREE, figure, mat, flow, ground } from '../../assets/three/fig3d.js';
//   figure('f1', { bg: 0xeaf2f6, cam: { tgt:[0,1,0], dist:9, th:.5, ph:.3 },
//     steps: [{ b:'①はじめ', note:'…', cam:{…省略可} }, { b:'②つぎ', note:'…' }], auto: 5,      // auto＝触るまで自動で次へ（秒）
//     ctl: [{ id:'n', label:'人数', min:1, max:10, step:1, val:3, fmt:v=>v+'人' }],
//     build(s) { s.scene.add(...); s.label('名前',[x,y,z],{acc:true}); return (t, dt) => { s.step, s.st(その段階の秒数), s.v.n … }; } });
// s = { THREE, scene, camera, sun, hemi, el, mobile, label, onFrame, A(anim3d の animator), v, step, st, setStep, cam, goal }
import * as THREE from './three.module.js';
import { animator } from './anim3d.js';
export { THREE };
export const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.7, metalness: 0, ...o });
const REDUCE = matchMedia('(prefers-reduced-motion:reduce)').matches;
const mobile = matchMedia('(max-width:640px)').matches;
let R = null, RW = 0, RH = 0, bad = false, last = 0, on = false, slow = 0, prMax = 2;
const figs = [];
function getR() {
  if (R || bad) return R;
  try {
    R = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    R.setPixelRatio(1); R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.12;
    R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.setScissorTest(true);
    R.domElement.addEventListener('webglcontextlost', e => e.preventDefault());
  } catch (e) { bad = true; }
  return R;
}
export function figure(id, cfg) {
  const box = document.getElementById(id); if (!box) return null;
  const el = box.querySelector('.fig3d-stage'), load = el.querySelector('.load');
  const f = { box, el, cfg, vis: false, built: false, play: !REDUCE, t: 0, labels: [], fns: [], touched: -9, dirty: true };
  figs.push(f);
  new IntersectionObserver(es => { f.vis = es[es.length - 1].isIntersecting; if (f.vis) { if (!f.built) build(f, load); start(); } }, { rootMargin: '120px' }).observe(el);
  return f;
}
function build(f, load) {
  f.built = true;
  if (!getR()) { if (load) load.textContent = 'この端末では3Dの図を表示できません。下の説明を読んでください。'; f.dead = true; return; }
  const { cfg, el, box } = f;
  const cv = document.createElement('canvas'); el.prepend(cv); f.cv = cv; f.g = cv.getContext('2d');
  const scene = new THREE.Scene(); if (cfg.bg != null) scene.background = new THREE.Color(cfg.bg);
  if (cfg.fog) scene.fog = new THREE.Fog(cfg.bg, cfg.fog[0], cfg.fog[1]);
  const camera = new THREE.PerspectiveCamera(cfg.fov || 32, 16 / 9, cfg.near || 0.1, cfg.far || 500);
  const hemi = new THREE.HemisphereLight(0xffffff, 0xb9b4aa, cfg.hemi ?? 1.5); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff4e2, cfg.sunI ?? 2.2); const S = cfg.size || 8; sun.position.set(-S * 0.7, S * 1.5, S);
  if (cfg.shadows !== false) { sun.castShadow = true; const c = sun.shadow.camera; c.left = c.bottom = -S; c.right = c.top = S; c.near = 0.1; c.far = S * 5; sun.shadow.mapSize.set(1024, 1024); sun.shadow.bias = -0.0005; sun.shadow.normalBias = S * 0.004; }
  scene.add(sun, sun.target);
  const V = o => ({ tgt: new THREE.Vector3(...o.tgt), dist: o.dist, th: o.th || 0, ph: o.ph ?? 0.3 });
  const c0 = cfg.cam || { tgt: [0, 0, 0], dist: 10, th: 0.4, ph: 0.3 };
  const s = f.s = { THREE, scene, camera, sun, hemi, el, box, mobile, cam: V(c0), goal: V(c0), v: {}, step: 0, st: 0, reduced: REDUCE,
    onFrame: fn => f.fns.push(fn),
    label(text, pos, { acc = false, dk = false, obj = null, pri = 0 } = {}) {
      const d = document.createElement('div'); d.className = 'lbl' + (acc ? ' acc' : '') + (dk ? ' dk' : ''); d.textContent = text; el.appendChild(d);
      const L = { el: d, p: new THREE.Vector3(...pos), obj, show: true, pri: pri + (acc ? 1 : 0), w: 0, set(x) { if (d.textContent !== x) { d.textContent = x; L.w = 0; } }, at(x, y, z) { L.p.set(x, y, z); } };
      f.labels.push(L); f.labels.sort((a, b) => b.pri - a.pri); return L;
    },
    setCam(o) { const g = V({ tgt: s.goal.tgt.toArray(), dist: s.goal.dist, th: s.goal.th, ph: s.goal.ph, ...o }); s.goal.tgt.copy(g.tgt); s.goal.dist = g.dist; s.goal.th = g.th; s.goal.ph = g.ph; },
    setStep(i, user) { s.step = i; s.st = 0; f.dirty = true; const q = cfg.steps && cfg.steps[i]; if (q) { if (q.cam) s.setCam(q.cam); if (f.note) f.note.textContent = q.note || ''; f.btns.forEach((b, j) => b.classList.toggle('on', j === i)); } if (user) f.stop = true; if (s.onStep) s.onStep(i); } };
  s.A = animator(s);
  // 段階のボタン・スライダー・説明
  const cap = box.querySelector('figcaption'), put = e => box.insertBefore(e, cap);
  if (cfg.steps) {
    const row = document.createElement('div'); row.className = 'fig3d-row'; f.btns = cfg.steps.map((q, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = q.b; b.onclick = () => { s.setStep(i, true); if (!f.play) toggle(true); }; row.appendChild(b); return b; }); put(row);
    if (cfg.steps.some(q => q.note)) { f.note = document.createElement('p'); f.note.className = 'fig3d-note'; put(f.note); }
  }
  for (const c of cfg.ctl || []) {
    s.v[c.id] = c.val; const d = document.createElement('div'); d.className = 'fig3d-ctl'; const iid = box.id + '-' + c.id, fmt = c.fmt || (x => x);
    d.innerHTML = '<div class="r"><label for="' + iid + '"></label><b></b></div><input type="range" id="' + iid + '">'; d.querySelector('label').textContent = c.label; const o = d.querySelector('b'), i = d.querySelector('input');
    Object.assign(i, { min: c.min, max: c.max, step: c.step || 1 }); i.value = c.val; o.textContent = fmt(+c.val);
    i.oninput = () => { s.v[c.id] = +i.value; o.textContent = fmt(+i.value); f.dirty = true; f.stop = true; if (s.onCtl) s.onCtl(c.id, +i.value); }; put(d);
  }
  const pp = document.createElement('button'); pp.type = 'button'; pp.className = 'fig3d-pp';
  const toggle = x => { f.play = x; f.dirty = true; pp.textContent = x ? '❚❚' : '▶'; pp.setAttribute('aria-label', x ? '動きを止める' : '動かす'); };
  toggle(f.play); pp.onclick = () => toggle(!f.play); if (cfg.still !== true) el.appendChild(pp);
  // 指・マウスで回す（縦のスクロールは邪魔しない）
  let drag = null;
  el.addEventListener('pointerdown', e => { if (e.target.closest('button')) return; drag = { x: e.clientX, y: e.clientY, th: s.goal.th, ph: s.goal.ph }; el.classList.add('drag'); });
  addEventListener('pointermove', e => { if (!drag) return; s.goal.th = drag.th - (e.clientX - drag.x) * 0.008; s.goal.ph = Math.max(cfg.phMin ?? -0.2, Math.min(1.5, drag.ph + (e.clientY - drag.y) * 0.005)); f.touched = f.wall || 0; f.dirty = true; });
  const up = () => { drag = null; el.classList.remove('drag'); }; addEventListener('pointerup', up); addEventListener('pointercancel', up);
  try { f.upd = cfg.build(s) || null; } catch (e) { window.__figErr = String(e && e.stack || e); console.error(e); }
  if (cfg.steps) s.setStep(0);
  if (load) load.remove();
  (window.__figs = window.__figs || {})[box.id] = s;
}
const tmp = new THREE.Vector3();
function draw(f, dt) {
  const { s, el, cfg } = f, w = el.clientWidth, h = el.clientHeight; if (!w || !h) return;
  f.wall = (f.wall || 0) + dt; const k = 1 - Math.pow(0.004, dt), c = s.cam, g = s.goal;
  if (f.play) { f.t += dt; s.st += dt; if (cfg.auto && cfg.steps && !f.stop && s.st > (cfg.steps[s.step].sec || cfg.auto)) s.setStep((s.step + 1) % cfg.steps.length); }
  c.tgt.lerp(g.tgt, k); c.dist += (g.dist - c.dist) * k; c.ph += (g.ph - c.ph) * k; c.th += (g.th - c.th) * k;
  const idle = Math.min(1, Math.max(0, (f.wall - f.touched - 2.5) / 2)), sw = REDUCE ? 0 : idle * (cfg.swing ?? 0.16) * Math.sin(f.t * 0.45);
  if (cfg.spin && f.play && !REDUCE) { g.th += cfg.spin * dt * idle; }
  s.camera.aspect = w / h; const D = c.dist * Math.max(1, 1.55 / s.camera.aspect), th = c.th + sw;
  s.camera.position.set(c.tgt.x + D * Math.sin(th) * Math.cos(c.ph), c.tgt.y + D * Math.sin(c.ph), c.tgt.z + D * Math.cos(th) * Math.cos(c.ph));
  s.camera.lookAt(c.tgt); s.camera.updateProjectionMatrix();
  const d2 = f.play ? dt : 0; for (const fn of f.fns) fn(f.t, d2); if (f.upd) f.upd(f.t, d2);
  const pr = Math.min(prMax, window.devicePixelRatio || 1), pw = Math.round(w * pr), ph = Math.round(h * pr);
  if (f.cv.width !== pw || f.cv.height !== ph) { f.cv.width = pw; f.cv.height = ph; }
  if (pw > RW || ph > RH) { RW = Math.max(RW, pw); RH = Math.max(RH, ph); R.setSize(RW, RH, false); }
  R.setViewport(0, 0, pw, ph); R.setScissor(0, 0, pw, ph); R.render(s.scene, s.camera);
  f.g.clearRect(0, 0, pw, ph); f.g.drawImage(R.domElement, 0, RH - ph, pw, ph, 0, 0, pw, ph);
  // 名札（重なったら上下へよける・よけきれないときは大事でない方を消す）
  const put = [];
  for (const l of f.labels) {
    if (l.obj) { l.obj.getWorldPosition(tmp); tmp.add(l.p); } else tmp.copy(l.p);
    tmp.project(s.camera); let ok = l.show && tmp.z < 1 && Math.abs(tmp.x) < 1.02 && Math.abs(tmp.y) < 1.02;
    if (ok) {
      l.el.style.display = ''; if (!l.w) { l.w = l.el.offsetWidth; l.h = l.el.offsetHeight; }
      let x = Math.max(4, Math.min(w - l.w - 4, (tmp.x + 1) / 2 * w - l.w / 2)); const y0 = (1 - tmp.y) / 2 * h - l.h - 4; ok = false;
      for (const o of [0, -1, 1, -2, 2]) { const y = Math.max(4, Math.min(h - l.h - 4, y0 + o * (l.h + 3))); if (!put.some(q => x < q[0] + q[2] + 3 && x + l.w + 3 > q[0] && y < q[1] + q[3] + 2 && y + l.h + 2 > q[1]) && !(cfg.still !== true && x + l.w > w - 48 && y + l.h > h - 48)) { put.push([x, y, l.w, l.h]); l.el.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)'; ok = true; break; } }
    }
    if (!ok) l.el.style.display = 'none';
  }
}
function loop(now) {
  const list = figs.filter(f => f.vis && f.built && !f.dead);
  if (!list.length) { on = false; return; }
  requestAnimationFrame(loop);
  const raw = last ? now - last : 16; last = now; const dt = Math.min(0.1, raw / 1000);
  if (raw < 400) { slow = slow * 0.96 + raw * 0.04; if (slow > 34 && prMax > 1) { prMax = Math.max(1, prMax - 0.5); slow = 16; } }   // 重い端末では細かさを下げる
  for (const f of list) { try { draw(f, dt); } catch (e) { if (!f.err) { f.err = 1; window.__figErr = String(e && e.stack || e); console.error(e); } } }
}
function start() { if (!on) { on = true; last = 0; requestAnimationFrame(loop); } }

// ---- よく使う部品 ----
// 丸い台（影が落ちる地面）
export function ground(s, { r = 6, color = 0xdfe7ea, y = 0, h = 0.25, edge = 0xc9d5da } = {}) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.02, h, 72), [mat(edge), mat(color), mat(edge)]); m.position.y = y - h / 2; m.receiveShadow = true; s.scene.add(m); return m;
}
// 道に沿って流れる粒（血液・電流・お金・熱・空気など）。o.set({speed,color,n,on})
export function flow(s, pts, { n = 40, color = 0xe2574c, size = 0.09, speed = 0.15, spread = 0, closed = false, glow = false } = {}) {
  const curve = pts.getPointAt ? pts : new THREE.CatmullRomCurve3(pts.map(p => p.isVector3 ? p : new THREE.Vector3(...p)), closed);
  const m = new THREE.InstancedMesh(new THREE.SphereGeometry(size, 12, 9), glow ? new THREE.MeshBasicMaterial({ color }) : mat(color, { roughness: 0.4 }), n); m.frustumCulled = false; s.scene.add(m);
  const off = Array.from({ length: n }, () => [(Math.random() - 0.5) * spread, (Math.random() - 0.5) * spread, (Math.random() - 0.5) * spread, Math.random() * 0.4 + 0.8]), M = new THREE.Matrix4(), p = new THREE.Vector3();
  const o = { mesh: m, curve, speed, u: 0, on: true, k: 1 };
  s.onFrame((t, dt) => { m.visible = o.on; if (!o.on) return; o.u += dt * o.speed; const c = Math.round(n * o.k); m.count = c; for (let i = 0; i < c; i++) { let u = (i / c + o.u) % 1; if (u < 0) u += 1; curve.getPointAt(u, p); const f = off[i], z = f[3] * (closed ? 1 : Math.min(1, Math.min(u, 1 - u) * 14)); M.makeScale(z, z, z); M.setPosition(p.x + f[0], p.y + f[1], p.z + f[2]); m.setMatrixAt(i, M); } m.instanceMatrix.needsUpdate = true; });
  return o;
}
// 管（血管・導線・パイプ）
export function tube(s, pts, { r = 0.12, color = 0x9fb3bf, opacity = 1, closed = false } = {}) {
  const c = new THREE.CatmullRomCurve3(pts.map(p => p.isVector3 ? p : new THREE.Vector3(...p)), closed), m = new THREE.Mesh(new THREE.TubeGeometry(c, 90, r, 14, closed), mat(color, opacity < 1 ? { transparent: true, opacity, depthWrite: false, side: THREE.DoubleSide } : {})); m.castShadow = opacity === 1; s.scene.add(m); return Object.assign(m, { curve: c });
}
// 影つきの部品を足す
export function add(s, geo, material, pos = [0, 0, 0], parent) { const m = new THREE.Mesh(geo, typeof material === 'number' ? mat(material) : material); m.position.set(...pos); m.castShadow = m.receiveShadow = true; (parent || s.scene).add(m); return m; }
