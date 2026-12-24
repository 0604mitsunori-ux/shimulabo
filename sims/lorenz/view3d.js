// ローレンツ・アトラクタ 3D（上の図が計算した点の列をそのまま読み、指で回せる立体の線にする）
// 座標：ローレンツの (x, y, z) → 3D の (x, z−25, −y)。z が上。正面（th=0）は、上の図の回りはじめと同じ x–z の向き（蝶の形）
// 2本目（緑）：最初の位置を x の向きに EPS だけずらし、上の図と同じ式・同じきざみ・同じ歩数で進める
import { THREE, createView } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const L = window.__lorenz;
if (!L) throw new Error('lorenz: hook not found');
const MAX = 5000;        // 上の図が残す点の数と同じ
const EPS = 0.0001;      // 2本目の最初の位置のずれ
const ZC = 25;           // z=25 を3Dの中心（高さ0）にする
const SM = innerWidth < 520;
const K = SM ? 0.85 : 1;   // スマホは枠がたて長になるぶん、少し近づける（模型は x±21・y±28・z0〜50）

const v = createView($('view3d'), {
  views: {
    persp: { tgt: [0, 0, 0], dist: 120 * K, th: 0.65, ph: 0.32 },
    front: { tgt: [0, 0, 0], dist: 115 * K, th: 0, ph: 0 },
    top: { tgt: [0, 0, 0], dist: 125 * K, th: 0, ph: 1.45 },
    side: { tgt: [0, 0, 0], dist: 115 * K, th: Math.PI / 2, ph: 0 },
  },
  camRow: '#camRow3d', bg: 0x0b1020, shadows: false, minDist: 30, maxDist: 300,
});
const { scene } = v;
if (SM) { const c = v.camera; c.setViewOffset(1, 1, 0, -0.05, 1, 1); c.aspect = (v.el.clientWidth || 16) / (v.el.clientHeight || 10); c.updateProjectionMatrix(); }   // 左上の説明の箱をよけて、少し下げる

// ---- 軸（x・y は z=0 の高さ、z は 0〜50） ----
{
  const P = [[-25, -ZC, 0], [25, -ZC, 0], [0, -ZC, -30], [0, -ZC, 30], [0, -ZC, 0], [0, ZC, 0]].map(p => new THREE.Vector3(...p));
  scene.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(P), new THREE.LineBasicMaterial({ color: 0x64748b, transparent: true, opacity: 0.55 })));
  v.label('x', [28, -ZC, 0]); v.label('y', [0, -ZC, -33]); const lz = v.label('z', [0, ZC - 1, 0]); lz.el.style.marginLeft = '13px';
  v.onFrame(() => { lz.show = v.cam.ph < 1.1; });
  const fl = new THREE.GridHelper(60, 12, 0x334155, 0x1e293b); fl.position.y = -ZC - 0.05; scene.add(fl);   // 床（z=0）
}

// ---- 軌跡の線（最初に最大の長さで作り、位置の書きかえと setDrawRange で伸ばす） ----
const c = new THREE.Color();
function lut(hue, sat, lig) {   // 古い所は暗く、新しい所ほど明るく
  const a = new Float32Array(MAX * 3);
  for (let i = 0; i < MAX; i++) { const f = i / (MAX - 1); c.setHSL(hue(f), sat, lig * (0.3 + 0.7 * f), THREE.SRGBColorSpace); a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b; }
  return a;
}
function mkLine(lutArr, order, thick) {
  const g = new THREE.BufferGeometry(), pos = new Float32Array(MAX * 3), col = new Float32Array(MAX * 3);
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3).setUsage(THREE.DynamicDrawUsage));
  g.setDrawRange(0, 0);
  const m = new THREE.LineBasicMaterial({ vertexColors: true });
  const a = new THREE.Line(g, m), b = new THREE.Line(g, m);   // 少しずらして重ね、線を太く見せる
  a.frustumCulled = b.frustumCulled = false; b.position.set(thick, thick, 0); a.renderOrder = b.renderOrder = order;
  scene.add(a, b);
  const sh = new THREE.Line(g, new THREE.LineBasicMaterial({ color: order > 1 ? 0x475569 : 0x1f5138, transparent: true, opacity: 0.4 })); sh.frustumCulled = false; sh.scale.y = 0; sh.position.y = -ZC; scene.add(sh);   // 床にうつる影（立体の向きが分かるように）
  return { g, pos, col, a, b, sh, lut: lutArr, n: -1, last: null };
}
const T1 = mkLine(lut(f => ((f * 200 + 190) % 360) / 360, 0.9, 0.62), 2, 0.12);   // 上の図と同じ色の移りかわり（重なっている間は、こちらを手前に描く）
const T2 = mkLine(lut(() => 0.38, 0.85, 0.5), 1, 0);                    // 2本目は緑
function put(T, pts) {
  const n = Math.min(pts.length, MAX), o = pts.length - n, last = n ? pts[pts.length - 1] : null;
  if (last === T.last && n === T.n) return;   // 変わっていなければ何もしない
  const P = T.pos;
  for (let i = 0; i < n; i++) { const p = pts[o + i], j = i * 3; P[j] = p[0]; P[j + 1] = p[2] - ZC; P[j + 2] = -p[1]; }
  T.g.attributes.position.needsUpdate = true; T.g.setDrawRange(0, n);
  if (n !== T.n) {
    const C = T.col, U = T.lut, m = n > 1 ? (MAX - 1) / (n - 1) : 0;
    for (let i = 0; i < n; i++) { const k = Math.round(i * m) * 3, j = i * 3; C[j] = U[k]; C[j + 1] = U[k + 1]; C[j + 2] = U[k + 2]; }
    T.g.attributes.color.needsUpdate = true;
  }
  T.n = n; T.last = last;
}

// ---- 先頭の光る点 ----
const gcv = document.createElement('canvas'); gcv.width = gcv.height = 64;
{ const g = gcv.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.3, 'rgba(255,255,255,.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); }
const gtex = new THREE.CanvasTexture(gcv);
function mkHead(color) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(0.6, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }));
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: gtex, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); sp.scale.setScalar(6); m.add(sp);
  scene.add(m); return m;
}
const head1 = mkHead(0xffb45e), head2 = mkHead(0x4ade80);

// ---- 2本目：上の図が進んだ歩数だけ、同じ式で進める（見えていない間も歩数を数えつづける） ----
let arr0 = null, lastRef = null, ok2 = false, q = [0, 0, 0], p2 = [];
function track() {
  const pts = L.st().pts, n = pts.length; let add;
  if (pts !== arr0) {            // はじめて／「最初から」が押された（上の図は点の列を新しく作り直す）
    arr0 = pts; q = [L.p0[0] + EPS, L.p0[1], L.p0[2]]; p2 = [];
    ok2 = n < MAX; add = n;      // もう5000点たまった後では、何歩進んだか分からないので2本目は出さない
  } else {
    let i = n - 1; while (i >= 0 && pts[i] !== lastRef) i--;
    if (i < 0 && lastRef) { ok2 = false; add = 0; } else add = n - 1 - i;
  }
  lastRef = n ? pts[n - 1] : null;
  if (!ok2) return;
  const s = L.s, r = L.r, b = L.b, dt = L.dt; let px = q[0], py = q[1], pz = q[2];
  for (let k = 0; k < add; k++) { const dx = s * (py - px), dy = px * (r - pz) - py, dz = px * py - b * pz; px += dx * dt; py += dy * dt; pz += dz * dt; p2.push([px, py, pz]); }
  q = [px, py, pz];
  if (p2.length > MAX) p2.splice(0, p2.length - MAX);
}
(function tick() { requestAnimationFrame(tick); try { track(); } catch (e) { window.__err = String(e && e.stack || e); } })();

// 動きを減らす設定の端末では止めておき、上の図を操作したときだけ、そのときの形に書きかえる
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
let liveUntil = performance.now() + 700;
if (RM) for (const e of ['input', 'change', 'click', 'pointermove']) (document.querySelector('.panel') || document).addEventListener(e, () => { liveUntil = performance.now() + 350; });
const still = () => RM && performance.now() > liveUntil;
if (!RM) { v.cam.dist *= 1.4; v.cam.th -= 0.6; }   // 出だしだけ、カメラがゆっくり寄る

// ---- 表示 ----
const hud = $('hud3d'); if (SM) { hud.style.fontSize = '11px'; hud.style.padding = '3px 6px'; hud.style.left = hud.style.top = '6px'; }
const fd = d => d < 0.01 ? d.toFixed(5) : d < 1 ? d.toFixed(3) : d.toFixed(1);
let hkey = '';
v.onFrame(() => {
  track();
  if (still()) return;
  const S = L.st();
  put(T1, S.pts); head1.position.set(S.px, S.pz - ZC, -S.py);
  T2.a.visible = T2.b.visible = T2.sh.visible = head2.visible = ok2;
  let ds = '';
  if (ok2) { put(T2, p2); head2.position.set(q[0], q[2] - ZC, -q[1]); ds = fd(Math.hypot(S.px - q[0], S.py - q[1], S.pz - q[2])); }
  const spd = $('spd').value, key = spd + '|' + ds;
  if (key === hkey) return; hkey = key;
  hud.innerHTML = SM
    ? 'スピード <b>' + spd + '</b>' + (ok2 ? '・2本の距離 <b>' + ds + '</b>' : '<br>「最初から」で2本目が出ます')
    : 'スピード：<b>' + spd + '</b><br>' + (ok2 ? '2本の間の距離：<b>' + ds + '</b>' : '「最初から」を押すと、2本目（緑）が出ます')
      + '<br><span style="font-size:11px">にじ色＝上の図と同じ線・<span style="color:#16a34a">緑</span>＝' + EPS + ' ずらした線</span>';
});
hud.style.display = '';

// ---- 保険：速くスクロールしたとき、共通部品の「見えているか」の判定が古いままで絵が止まることがある。見えているのに描かれていなければ、ここから描く ----
{ let vis = true, n = 0, seen = -1; v.onFrame(() => { n++; });
  new IntersectionObserver(es => { vis = es[es.length - 1].isIntersecting; }).observe(v.el);
  (function watch(now) { requestAnimationFrame(watch); if (vis && n === seen) { try { v.step(now); } catch (e) { window.__err = String(e && e.stack || e); } } seen = n; })(performance.now()); }
