import { THREE, createView, earthTexture } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const R = 4, DEG = Math.PI / 180, LON0 = 150, LATMAX = 80, NX = 180, NY = 80, EARTH = 6371;
const v = createView($('view'), {
  views: { front: { tgt: [0, 0, 0], dist: 24, th: 0, ph: 0.12 }, north: { tgt: [0, 0, 0], dist: 24, th: 0, ph: 1.2 }, west: { tgt: [0, 0, 0], dist: 24, th: -1.2, ph: 0.3 } },
  camRow: '#camRow', bg: 0xeef1f3, shadows: false, minDist: 8, maxDist: 70,
});
const { scene } = v; v.hemi.intensity = 1.6; v.sun.intensity = 0.35;
const mercY = la => Math.log(Math.tan(Math.PI / 4 + la * DEG / 2));
let K = 0, PROJ = 'merc';
// 球の点と地図の点を、k（0＝地球儀、1＝地図）でつなぐ。地図は経度150°を中心にする
function pos(lon, lat, k, r = R) {
  let dl = ((lon - LON0 + 540) % 360) - 180; const a = lat * DEG, b = dl * DEG;
  const sx = r * Math.cos(a) * Math.sin(b), sy = r * Math.sin(a), sz = r * Math.cos(a) * Math.cos(b);
  const fx = R * b, fy = R * (PROJ === 'merc' ? mercY(Math.max(-LATMAX, Math.min(LATMAX, lat))) : a), fz = (r - R);
  // 途中は、円筒に広げてから平らにする
  const k1 = Math.min(1, k * 2), k2 = Math.max(0, k * 2 - 1);
  const cx = R * Math.sin(b), cz = R * Math.cos(b), cyl = [cx * (r / R), fy, cz * (r / R)];
  const m1 = [sx + (cyl[0] - sx) * k1, sy + (cyl[1] - sy) * k1, sz + (cyl[2] - sz) * k1];
  if (k2 <= 0) return m1;
  const bb = b * (1 - k2); const rad = k2 >= 0.999 ? 0 : R / (1 - k2);   // 円筒を開く
  const ux = k2 >= 0.999 ? fx : rad * Math.sin(bb), uz = k2 >= 0.999 ? R : rad * Math.cos(bb) - rad + R;
  return [ux, fy, uz + fz - R * k2];
}
const geo = new THREE.BufferGeometry(); { const p = [], uv = [], idx = [];
  for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) { const lon = LON0 - 180 + 360 * i / NX, lat = -LATMAX + 2 * LATMAX * j / NY; p.push(0, 0, 0); uv.push((lon + 180) / 360, (lat + 90) / 180); }
  for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) { const a = j * (NX + 1) + i, b = a + 1, c = a + NX + 1, d = c + 1; idx.push(a, b, c, b, d, c); }
  geo.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); }
const mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide })); scene.add(mesh);
const core = new THREE.Mesh(new THREE.SphereGeometry(R * 0.985, 48, 32), new THREE.MeshBasicMaterial({ color: 0xcfe3f2 })); scene.add(core);
earthTexture({ grid: true }).then(t => { t.wrapS = THREE.RepeatWrapping; mesh.material.map = t; mesh.material.needsUpdate = true; });
const CITY = { tokyo: ['東京', 139.7, 35.7], london: ['ロンドン', -0.1, 51.5], ny: ['ニューヨーク', -74.0, 40.7], sf: ['サンフランシスコ', -122.4, 37.8], sydney: ['シドニー', 151.2, -33.9], sp: ['サンパウロ', -46.6, -23.6], cairo: ['カイロ', 31.2, 30.0], anc: ['アンカレジ', -149.9, 61.2] };
$('dest').innerHTML = Object.entries(CITY).filter(([k]) => k !== 'tokyo').map(([k, c]) => '<option value="' + k + '">' + c[0] + '</option>').join(''); $('dest').value = 'ny';
const mkLine = (col, w) => { const l = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: col })); scene.add(l); return l; };
const gc = mkLine(0xd6352b), rh = mkLine(0x2c6b86);
const lT = v.label('東京', [0, 0, 0], { accent: true }), lD = v.label('', [0, 0, 0], { accent: true }), lG = v.label('グリーンランド', [0, 0, 0], { sub: true }), lAf = v.label('アフリカ', [0, 0, 0], { sub: true });
const dT = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 8), new THREE.MeshBasicMaterial({ color: 0x22262b })), dD = dT.clone(); scene.add(dT, dD);
const vec = (lo, la) => { const a = la * DEG, b = lo * DEG; return new THREE.Vector3(Math.cos(a) * Math.cos(b), Math.cos(a) * Math.sin(b), Math.sin(a)); };
function paths(A, B) {
  const a = vec(A[1], A[2]), b = vec(B[1], B[2]), om = Math.acos(Math.max(-1, Math.min(1, a.dot(b)))), G = [], RH = [], n = 96;
  for (let i = 0; i <= n; i++) { const t = i / n, p = a.clone().multiplyScalar(Math.sin((1 - t) * om) / Math.sin(om)).add(b.clone().multiplyScalar(Math.sin(t * om) / Math.sin(om))); G.push([Math.atan2(p.y, p.x) / DEG, Math.asin(p.z) / DEG]); }
  // 等角航路（メルカトル図法の地図でまっすぐな線）。経度150°中心の地図の上で、東京から短い方向へ
  let dlo = ((B[1] - A[1] + 540) % 360) - 180; const xa = ((A[1] - LON0 + 540) % 360) - 180; if (xa + dlo > 180) dlo -= 360; if (xa + dlo < -180) dlo += 360;
  const ya = mercY(A[2]), yb = mercY(B[2]);
  for (let i = 0; i <= n; i++) { const t = i / n, y = ya + (yb - ya) * t; RH.push([A[1] + dlo * t, (2 * Math.atan(Math.exp(y)) - Math.PI / 2) / DEG]); }
  const dq = Math.abs(yb - ya) < 1e-9 ? Math.cos(A[2] * DEG) : (B[2] - A[2]) * DEG / (yb - ya);
  return { G, RH, dG: om * EARTH, dR: Math.hypot((B[2] - A[2]) * DEG, dq * dlo * DEG) * EARTH };
}
function update() {
  K = +$('k').value / 100; $('kL').textContent = K < 0.03 ? '地球儀' : K > 0.97 ? '世界地図' : Math.round(K * 100) + '%';
  const p = geo.attributes.position.array; let n = 0;
  for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) { const q = pos(LON0 - 180 + 360 * i / NX - (i === NX ? 1e-6 : 0) + (i === 0 ? 1e-6 : 0), -LATMAX + 2 * LATMAX * j / NY, K); p[n++] = q[0]; p[n++] = q[1]; p[n++] = q[2]; }
  geo.attributes.position.needsUpdate = true; geo.computeBoundingSphere(); core.visible = K < 0.02;
  const A = CITY.tokyo, B = CITY[$('dest').value], P = paths(A, B);
  const toLine = (arr, l) => { l.geometry.dispose(); const pts = []; let prev = null; for (const [lo, la] of arr) { const q = pos(lo, la, K, R * 1.012); const vq = new THREE.Vector3(q[0], q[1], q[2] + (K > 0.97 ? 0.03 : 0)); if (prev && K > 0.5 && Math.abs(vq.x - prev.x) > R * 2) { pts.push(prev.clone(), prev.clone()); } pts.push(vq); prev = vq; } l.geometry = new THREE.BufferGeometry().setFromPoints(pts); };
  toLine(P.G, gc); toLine(P.RH, rh);
  v.goal.dist = v.cam.dist = 24 + 13 * K;
  const at = (c, l, d) => { const q = pos(c[1], c[2], K, R * 1.015); l.at(q[0], q[1], q[2] + 0.05); if (d) d.position.set(q[0], q[1], q[2] + 0.03); };
  at(A, lT, dT); at(B, lD, dD); lD.set(B[0]); at(['', -42, 72], lG); at(['', 20, 5], lAf);
  const over = (P.dR / P.dG - 1) * 100;
  $('big').textContent = Math.round(P.dG).toLocaleString(); $('sub').textContent = '東京 → ' + B[0] + ' の最短コース（赤い線・大圏コース）';
  $('sR').textContent = Math.round(P.dR).toLocaleString() + ' km（青い線）'; $('sO').textContent = '＋' + Math.round(P.dR - P.dG).toLocaleString() + ' km（' + over.toFixed(1) + '%長い）'; $('sM').textContent = '緯度60°で2倍・緯度' + LATMAX + '°で約' + (1 / Math.cos(LATMAX * DEG)).toFixed(1) + '倍';
  $('resNote').innerHTML = '<strong>地図でまっすぐな線は、最短コースとはかぎらない。</strong><br>丸い地球を平らな地図にすると、きょり・面積・形・方位のどれかが正しくなくなります。メルカトル図法は<b>角度（方位）が正しい</b>かわりに、緯度が高いほど大きく引きのばされます。<br>赤い線は地球儀の上でいちばん短いコース、青い線はメルカトル図法の地図でまっすぐに引いたコースです。「地球儀 ⇔ 地図」を動かすと、地図では曲がって見える赤い線が、地球儀の上ではまっすぐ（いちばん短い）だと分かります。<br>グリーンランド（約217万km²）は、地図ではアフリカ（約3,037万km²）と同じくらいに見えますが、本当は約14分の1です。';
  window.SHARE = '東京→' + B[0] + 'の最短コースは' + Math.round(P.dG).toLocaleString() + 'km✈️ 地図でまっすぐ進むと' + Math.round(P.dR - P.dG).toLocaleString() + 'km遠回り\n地球儀が世界地図に開く3D👇';
}
// 地球儀のあいだは、うら側にあるラベルをかくす
const _c = new THREE.Vector3();
v.onFrame(() => { for (const l of [lT, lD, lG, lAf]) l.show = K > 0.5 || l.p.dot(_c.copy(v.camera.position)) > 0; });
let playing = false, dir = 1;
$('playBtn').onclick = () => { playing = !playing; dir = K >= 0.99 ? -1 : 1; $('playBtn').textContent = playing ? '❚❚ 止める' : '▶ 地図にひらく'; };
v.onFrame((t, dt) => { if (!playing) return; let k = K + dir * dt / 4; if (k >= 1 || k <= 0) { k = Math.max(0, Math.min(1, k)); playing = false; $('playBtn').textContent = k >= 1 ? '▶ 地球儀にもどす' : '▶ 地図にひらく'; } $('k').value = k * 100; update(); });
$('k').addEventListener('input', () => { playing = false; update(); }); $('dest').addEventListener('input', update);
update();
