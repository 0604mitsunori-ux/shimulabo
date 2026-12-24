// 寒冷前線・温暖前線 3D（上の天気図を地表にして、高さ約11kmまでの大気を箱にした模型）
// 東＝+x、北＝-z、上＝+y。横 1 = 100km、高さは約100倍に強調（上の断面図の2倍。前線面のちがいを見やすくするため）。前線・雨の式はページのJS（window.__zensen）をそのまま使う
// 低気圧といっしょに動く部品は sys にまとめ、箱の外にはみ出した分は切り取る（clippingPlanes）
import { THREE, createView } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const F = window.__zensen;
const S = 0.01, VE = 100, GW = 2880, YN = 225, YS = -567, ZTOP = 11, ZCAP = 10.6, XST = 1800;   // km（天気図の範囲・箱の高さ・前線面の上限・観測地点）
const HX = GW / 2 * S, HZ = (YN - YS) / 2 * S, YC = (YN + YS) / 2, XWEST = -4300, XEAST = 3100;
const LX = x => x * S, Z = y => -(y - YC) * S, Y = z => z * VE * S;
const PI = Math.PI, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const xw = s => F.xwf(s), xcd = s => F.xcf(s), Rw = s => 320 - 0.25 * s;

const SMV = matchMedia('(max-width:640px)').matches, TX = SMV ? 3.4 : 0;   // スマホは観測地点のまわりを大きく見せる
const v = createView($('view3d'), {
  views: {
    persp: { tgt: [TX, 4, 0], dist: SMV ? 25 : 37, th: 0.36, ph: 0.36 },
    south: { tgt: [TX, 4.3, 0], dist: SMV ? 23.5 : 35.5, th: 0, ph: 0.04 },
    top: { tgt: [TX, 0, 0.3], dist: SMV ? 22 : 36, th: 0, ph: 1.5 },
  },
  camRow: '#camRow3d', bg: 0xdfe8f1, shadows: false, minDist: 8, maxDist: 110,
});
const { scene } = v, SM = v.mobile;
v.hemi.intensity = 1.9; v.sun.intensity = 1.7;
function shift(sx, sy) { const c = v.camera; c.setViewOffset(1, 1, -sx, -sy, 1, 1); c.aspect = (v.el.clientWidth || 16) / (v.el.clientHeight || 10); c.updateProjectionMatrix(); }   // 左上の説明の箱をよけて、絵を画面の中でずらす
if (SM) shift(0, 0.09); else shift(0, 0.07);
// 南の面（最後の1枚）は動かせる：ななめ・横からは、観測地点を通る線で切って、その断面を手前に見せる
const CLIPG = [new THREE.Plane(new THREE.Vector3(1, 0, 0), HX), new THREE.Plane(new THREE.Vector3(-1, 0, 0), HX), new THREE.Plane(new THREE.Vector3(0, 0, 1), HZ), new THREE.Plane(new THREE.Vector3(0, 0, -1), HZ)];
const CLIP = [new THREE.Plane(new THREE.Vector3(1, 0, 0), HX), new THREE.Plane(new THREE.Vector3(-1, 0, 0), HX), new THREE.Plane(new THREE.Vector3(0, 0, 1), HZ), new THREE.Plane(new THREE.Vector3(0, 0, -1), HZ)];
const sys = new THREE.Group(), fixed = new THREE.Group(); scene.add(sys, fixed);

// ---- 前線面の形（ページの断面図と同じ式：温暖前線は180kmで1km、寒冷前線は60kmで1km上がる） ----
function start(s) {   // 前線面が始まる所 [温暖前線側のx, 寒冷前線側のx, そこの高さ]。中心より北（s<0）は2つの面が上空で出会う
  const a = xw(s), b = xcd(s);
  if (s >= 0) return [a, b, 0];
  const x = (a + 3 * b) / 4; return [x, x, (x - a) / 180];
}
const coldTop = (x, s) => clamp(Math.max((x - xw(s)) / 180, (xcd(s) - x) / 60), 0, ZCAP);   // 寒気の上の面の高さ km

// ---- 地表：上の天気図と同じもの（雨の範囲・等圧線・前線の記号・風の向き） ----
{
  const K = 0.5, MX0 = F.GX0 - F.GS / 2, MY1 = F.GY0 + (F.NY - 0.5) * F.GS, MWK = F.NX * F.GS, MHK = F.NY * F.GS;
  const mc = document.createElement('canvas'); mc.width = Math.round(MWK * K); mc.height = Math.round(MHK * K);
  const g = mc.getContext('2d'), PX = x => (x - MX0) * K, PY = y => (MY1 - y) * K;
  g.fillStyle = '#f8fafc'; g.fillRect(0, 0, mc.width, mc.height);
  g.imageSmoothingEnabled = true; g.drawImage(F.RC, 0, 0, mc.width, mc.height);
  F.ISO.forEach(L => { const s = L.sg; g.beginPath(); for (let k = 0; k < s.length; k += 4) { g.moveTo(PX(s[k]), PY(s[k + 1])); g.lineTo(PX(s[k + 2]), PY(s[k + 3])); } g.strokeStyle = L.lv % 20 === 0 ? '#334155' : '#64748b'; g.lineWidth = L.lv % 20 === 0 ? 2.4 : 1.4; g.stroke(); });
  g.strokeStyle = 'rgba(71,85,105,.55)'; g.fillStyle = 'rgba(71,85,105,.55)'; g.lineWidth = 2.6;
  for (let x = -3240; x <= 2900; x += 360) for (const y of [117, -108, -333, -558]) {
    const w = F.wind(x, y), ax = PX(x), ay = PY(y), x1 = ax - w.vx * 18, y1 = ay + w.vy * 18, x2 = ax + w.vx * 18, y2 = ay - w.vy * 18, an = Math.atan2(y2 - y1, x2 - x1);
    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
    g.beginPath(); g.moveTo(x2, y2); g.lineTo(x2 - 11 * Math.cos(an - 0.45), y2 - 11 * Math.sin(an - 0.45)); g.lineTo(x2 - 11 * Math.cos(an + 0.45), y2 - 11 * Math.sin(an + 0.45)); g.closePath(); g.fill();
  }
  const front = (L, col, cold) => {
    const P = L.map(p => [PX(p[0]), PY(p[1])]);
    g.strokeStyle = col; g.lineWidth = 6; g.lineJoin = 'round'; g.beginPath(); P.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke();
    g.fillStyle = col; let dist = 0, next = 32;
    for (let k = 1; k < P.length; k++) {
      const ax = P[k - 1][0], ay = P[k - 1][1], bx = P[k][0], by = P[k][1], L2 = Math.hypot(bx - ax, by - ay); if (L2 < 1e-6) continue;
      const tx = (bx - ax) / L2, ty = (by - ay) / L2, nx = ty, ny = -tx;
      while (next <= dist + L2) {
        const u = next - dist, px = ax + tx * u, py = ay + ty * u; g.beginPath();
        if (cold) { g.moveTo(px - tx * 12, py - ty * 12); g.lineTo(px + nx * 19, py + ny * 19); g.lineTo(px + tx * 12, py + ty * 12); }
        else { const a = Math.atan2(ty, tx); g.moveTo(px + tx * 12, py + ty * 12); g.arc(px, py, 12, a, a - Math.PI, true); }
        g.closePath(); g.fill(); next += 54;
      }
      dist += L2;
    }
  };
  front(F.WFL, '#dc2626', false); front(F.CFL, '#2563eb', true);
  const tx = (s, x, y, font, col) => { g.font = font; g.textAlign = 'center'; g.lineJoin = 'round'; g.lineWidth = 8; g.strokeStyle = 'rgba(255,255,255,.95)'; g.strokeText(s, x, y); g.fillStyle = col; g.fillText(s, x, y); };
  F.ISO.forEach(L => { if (L.lb) tx(String(L.lv), PX(L.lb[0]), PY(L.lb[1]) + 8, 'bold 22px sans-serif', '#334155'); });
  const cx = PX(0), cy = PY(0); g.strokeStyle = '#dc2626'; g.lineWidth = 5; g.beginPath(); g.moveTo(cx - 11, cy - 11); g.lineTo(cx + 11, cy + 11); g.moveTo(cx - 11, cy + 11); g.lineTo(cx + 11, cy - 11); g.stroke();
  tx('低', cx, cy - 20, 'bold 40px sans-serif', '#dc2626'); tx(String(Math.round(F.LOWP)), cx + 44, cy + 34, 'bold 24px sans-serif', '#b91c1c');
  F.HIGHS.forEach(h => { tx('高', PX(h[0]), PY(h[1]) + 14, 'bold 40px sans-serif', '#2563eb'); tx(String(Math.round(h[2])), PX(h[0]), PY(h[1]) + 46, 'bold 24px sans-serif', '#1d4ed8'); });
  const tex = new THREE.CanvasTexture(mc); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const map = new THREE.Mesh(new THREE.PlaneGeometry(MWK * S, MHK * S), new THREE.MeshBasicMaterial({ map: tex, clippingPlanes: CLIPG }));
  map.rotation.x = -Math.PI / 2; map.position.set(LX(MX0 + MWK / 2), 0.004, Z(MY1 - MHK / 2)); sys.add(map);
}
// 土台と箱のふち（動かない）
{
  const base = new THREE.Mesh(new THREE.BoxGeometry(2 * HX, 0.3, 2 * HZ), new THREE.MeshLambertMaterial({ color: 0xa8a29e })); base.position.y = -0.152; scene.add(base);
  const plain = new THREE.Mesh(new THREE.PlaneGeometry(2 * HX, 2 * HZ), new THREE.MeshBasicMaterial({ color: 0xeef2f6 })); plain.rotation.x = -Math.PI / 2; plain.position.y = 0.001; scene.add(plain);
  const fr = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(2 * HX, Y(ZTOP), 2 * HZ)), new THREE.LineBasicMaterial({ color: 0x64748b })); fr.position.y = Y(ZTOP) / 2; scene.add(fr);
}

// ---- 前線面（赤＝温暖前線の前線面、青＝寒冷前線の前線面） ----
function sheet(cols, color) {
  const NR = 66, pos = [], ix = [];
  for (let j = 0; j <= NR; j++) { const s = -YN + j * (YN - YS) / NR; for (const p of cols(s)) pos.push(LX(p[0]), Y(p[1]), Z(-s)); }
  for (let j = 0; j < NR; j++) { const a = j * 2, b = a + 2; ix.push(a, b, a + 1, a + 1, b, b + 1); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(ix); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color, transparent: true, opacity: 0.42, side: THREE.DoubleSide, depthWrite: false, clippingPlanes: CLIP }));
  m.renderOrder = 2; sys.add(m); return m;
}
const warmSheet = sheet(s => { const [a, , h] = start(s); return [[a, h], [a + (ZCAP - h) * 180, ZCAP]]; }, 0xdc2626);
const coldSheet = sheet(s => { const [, b, h] = start(s); return [[b, h], [b - (ZCAP - h) * 60, ZCAP]]; }, 0x2563eb);

// ---- 断面（東西の面）：寒気＝青、暖気＝うすいだいだい。s＝低気圧の中心から南への距離 km ----
function wall(s, oc, ow) {
  const [a, b, h] = start(s), P = (x, z) => new THREE.Vector2(LX(x), Y(z)), grp = new THREE.Group();
  const cw = b - (ZCAP - h) * 60, ce = a + (ZCAP - h) * 180;
  const cold = s >= 0 ? [[P(XWEST, 0), P(XWEST, ZCAP), P(cw, ZCAP), P(b, 0)], [P(a, 0), P(ce, ZCAP), P(XEAST, ZCAP), P(XEAST, 0)]]
    : [[P(XWEST, 0), P(XWEST, ZCAP), P(cw, ZCAP), P(a, h), P(ce, ZCAP), P(XEAST, ZCAP), P(XEAST, 0)]];
  const warm = [P(b, h), P(cw, ZCAP), P(XWEST, ZCAP), P(XWEST, ZTOP), P(XEAST, ZTOP), P(XEAST, ZCAP), P(ce, ZCAP)]; if (s >= 0) warm.push(P(a, 0));
  const face = (pts, color, opacity) => { const m = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(pts)), new THREE.MeshBasicMaterial({ color, transparent: true, opacity, side: THREE.DoubleSide, depthWrite: false, clippingPlanes: CLIP })); m.renderOrder = 1; grp.add(m); };
  cold.forEach(p => face(p, 0x93c5fd, oc)); face(warm, 0xfdba74, ow);
  const ln = (p, q, color) => grp.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(p.x, p.y, 0.01), new THREE.Vector3(q.x, q.y, 0.01)]), new THREE.LineBasicMaterial({ color, clippingPlanes: CLIP })));
  ln(P(b, h), P(cw, ZCAP), 0x2563eb); ln(P(a, h), P(ce, ZCAP), 0xdc2626);
  grp.position.z = Z(-s); sys.add(grp); return grp;
}
wall(-YS - 1, 0.5, 0.14); wall(-YN + 1, 0.4, 0.1);
// 東と西の面は、低気圧が動くと形が変わるので毎回作り直す
function side(wx) {
  const NR = 44, mk = (color, opacity) => {
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array((NR + 1) * 6), 3));
    const ix = []; for (let j = 0; j < NR; j++) { const a = j * 2; ix.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } geo.setIndex(ix);
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color, transparent: true, opacity, side: THREE.DoubleSide, depthWrite: false, clippingPlanes: [CLIP[3]] })); m.frustumCulled = false; m.renderOrder = 1; fixed.add(m); return geo;
  };
  const gc = mk(0x93c5fd, 0.45), gw = mk(0xfdba74, 0.12);
  return xr => {
    const pc = gc.attributes.position, pw = gw.attributes.position;
    for (let j = 0; j <= NR; j++) { const s = -YN + j * (YN - YS) / NR, hh = Y(coldTop(xr, s)), z = Z(-s); pc.setXYZ(j * 2, wx, 0, z); pc.setXYZ(j * 2 + 1, wx, hh, z); pw.setXYZ(j * 2, wx, hh, z); pw.setXYZ(j * 2 + 1, wx, Y(ZTOP), z); }
    pc.needsUpdate = true; pw.needsUpdate = true;
  };
}
const sideW = side(-HX + 0.01), sideE = side(HX - 0.01);

// ---- 雲（小さな丸をたくさん集めて作る。場所・高さは上の断面図と天気図に合わせる） ----
const cloudMats = [], PF = [];   // PF＝[東西km, 高さkm, 北km, 横, たて, 奥行き, 色]
const bbW = y => { const u = clamp((y + 120) / 120, 0, 1), sv = u * u * (3 - 2 * u), q = Math.log(Math.max(1e-9, 3.2 * sv / 0.5)) - (y - 60) * (y - 60) / 45000; return q > 0 ? Math.sqrt(115200 * q) : 0; };
{
  let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, j = a => (rnd() - 0.5) * a, c1 = new THREE.Color(), c2 = new THREE.Color();
  const put = (x, z, y, rx, ry, rz, a, b = a, t = 0) => PF.push([x, z, y, rx, ry, rz, c1.set(a).lerp(c2.set(b), t).getHex()]);
  // 積乱雲：寒冷前線にそって並ぶ高い塔と、上で東へ広がるかなとこ雲
  for (let s = 45; s <= 640; s += 60) { const k = 0.6 + 0.4 * F.ss(30, 140, s), cx = xcd(s) + 4, hk = 0.75 + 0.25 * k;
    for (let i = 0; i < 16; i++) { const t = i / 15, r = (0.4 + 0.2 * Math.sin(PI * (0.15 + 0.8 * t))) * k * (0.8 + 0.4 * rnd()); put(cx + j(66 * k), (1.5 + 7.4 * t) * hk, -s + j(40), r, r * 1.2, r, 0x9dabbd, 0xffffff, Math.min(1, t * 1.7)); }
    for (let i = 0; i < 5; i++) put(cx + (-55 + i * 58) * k + j(14), (9.55 + j(0.25)) * hk, -s + j(26), 0.62 * k, 0.32, 0.5, 0xffffff); }
  // 乱層雲：温暖前線の前線面のすぐ上に、広くあつく広がる
  for (let s = 10; s <= 680; s += 62) { const n = Math.round((Rw(s) + 30) / 54); for (let i = 0; i <= n; i++) { const x = xw(s) - 10 + (Rw(s) + 20) * i / n, b = 1.25 + Math.max(0, x - xw(s)) / 180, tp = 4.75 - 0.6 * i / n;
    for (let q = 0; q < 3; q++) { const f = 0.8 + 0.5 * rnd(); put(x + j(44), b + (tp - b) * q / 2 + j(q ? 0.7 : 0.25), -s + j(54), 0.46 * f, 0.7 * f, 0.48 * f, 0x7f8ea3, 0xdce2ea, clamp(q / 2 + j(0.4), 0, 1)); } } }
  // 低気圧の中心のまわりの雲（天気図の雨の範囲の上）
  for (let y = -40; y <= 210; y += 62) { const w = bbW(y); if (w < 60) continue; const n = Math.round(2 * w / 105); for (let i = 0; i <= n; i++) { const x = 80 - w + 2 * w * i / n, b = Math.min(coldTop(x, -y) + 1.1, 3.4); for (let q = 0; q < 2; q++) { const f = 0.8 + 0.45 * rnd(); put(x + j(60), b + (4.7 - b) * q + j(0.6), y + j(50), 0.66 * f, 0.85 * f, 0.55 * f, 0x8c9aad, 0xdce2ea, clamp(q + j(0.4), 0, 1)); } } }
  // 高層雲・巻層雲・巻雲（うすい雲）
  for (let s = 20; s <= 660; s += 80) { const a = xw(s) + 0.6 * Rw(s), b = xw(s) + Rw(s) + 190; for (let i = 0; i < 4; i++) put(a + (b - a) * i / 3 + j(20), 6.0 - 0.12 * i + j(0.15), -s + j(20), 0.62, 0.24, 0.5, 0xe3e8ee); }
  for (let k = 0; k < 3; k++) for (let s = 25 + k * 35; s < 660; s += 105) for (let i = 0; i < 2; i++) put(xw(s) + Rw(s) + 170 + k * 28 + i * 95 + j(20), 7.8 + 0.5 * k, -s, 0.66, 0.07, 0.16, 0xffffff);
  // 晴れ間の積雲
  const cu = (x, s) => [[-24, 1.5, 25], [22, 1.55, 27], [0, 2.0, 29]].forEach(p => put(x + p[0], p[1], -s, p[2] * S, p[2] * S, p[2] * S, 0xffffff));
  for (let s = 215; s <= 560; s += 115) for (const f of [0.35, 0.65]) cu(xcd(s) + (xw(s) - xcd(s)) * f, s);
  for (let s = 110; s <= 560; s += 150) cu(xcd(s) - 200, s);
}
const puff = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, SM ? 1 : 2), new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, opacity: 1 }), PF.length); cloudMats.push(puff.material);
puff.frustumCulled = false; puff.renderOrder = 3; sys.add(puff);
{ const col = new THREE.Color(); PF.forEach((p, i) => puff.setColorAt(i, col.setHex(p[6]))); }
let puffKey = '';
function drawPuffs(sx, cutS) {   // 箱の外と、切り取った手前側の雲はかくす（ふちでは小さくする）
  const key = sx.toFixed(2) + '|' + cutS.toFixed(0); if (key === puffKey) return; puffKey = key; const m = puff.instanceMatrix.array;
  PF.forEach((p, i) => { const X = LX(p[0]) + sx, f = clamp((HX - Math.abs(X)) / 0.7, 0, 1) * clamp((cutS + p[2]) / 25 + 0.6, 0, 1), o = i * 16; m[o] = p[3] * f; m[o + 5] = p[4] * f; m[o + 10] = p[5] * f; m[o + 15] = 1; m[o + 12] = LX(p[0]); m[o + 13] = Y(p[1]); m[o + 14] = Z(p[2]); });
  puff.instanceMatrix.needsUpdate = true;
}

// ---- 雨（天気図の雨の範囲と同じ場所。寒冷前線＝せまい範囲の強い雨、温暖前線＝広い範囲の弱い雨） ----
const RH = [], RL = [];
{
  let sd = 12345; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  for (let s = 30; s <= 640; s += 9) for (let k = 0; k < (SM ? 2 : 4); k++) { const x = xcd(s) - 55 + 67 * rnd(), y = -s + (rnd() - 0.5) * 9; if (F.rain(x, y) >= 10) RH.push([x, y, 1.2, rnd()]); }
  const st = SM ? 46 : 32;
  for (let y = 270; y >= -640; y -= st) for (let x = -520; x <= 1040; x += st) { const xx = x + (rnd() - 0.5) * st * 0.8, yy = y + (rnd() - 0.5) * st * 0.8, r = F.rain(xx, yy); if (r >= 0.5 && r < 10) RL.push([xx, yy, Math.min(coldTop(xx, -yy) + 0.45, 3.2), rnd()]); }
}
function mkRain(list, color, opacity) {
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(list.length * 6), 3));
  const m = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color, transparent: true, opacity, clippingPlanes: CLIP })); m.frustumCulled = false; m.renderOrder = 4; sys.add(m);
  return (t, sp, len) => { const p = geo.attributes.position; list.forEach((r, i) => { const q = (t * sp + r[3]) % 1, top = Y(r[2]) * (1 - q), x = LX(r[0]), z = Z(r[1]); p.setXYZ(i * 2, x, top, z); p.setXYZ(i * 2 + 1, x - 0.03, Math.max(0, top - len), z); }); p.needsUpdate = true; };
}
const rainH = mkRain(RH, 0x1e40af, 0.9), rainL = mkRain(RL, 0x2563eb, 0.6);

// ---- 観測地点と断面図の線（上の図と同じ場所）、空気の動きの矢印 ----
const XS3 = (XST - GW / 2) * S;
const pole = new THREE.Group();
{ pole.scale.setScalar(2); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.8, 8), new THREE.MeshBasicMaterial({ color: 0x0f172a })); p.position.y = 0.4; const f = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.34, 4), new THREE.MeshBasicMaterial({ color: 0x0f766e })); f.rotation.z = -Math.PI / 2; f.position.set(0.19, 0.7, 0); pole.add(p, f); pole.position.x = XS3; fixed.add(pole); }
const dash = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-HX, 0.012, 0), new THREE.Vector3(HX, 0.012, 0)]), new THREE.LineDashedMaterial({ color: 0x0f766e, dashSize: 0.3, gapSize: 0.2 }));
dash.computeLineDistances(); fixed.add(dash);
function arrow3(p1, p2, color) {
  const a = new THREE.Vector3(LX(p1[0]), Y(p1[1]), 0), b = new THREE.Vector3(LX(p2[0]), Y(p2[1]), 0), d = b.clone().sub(a), len = d.length(), m = new THREE.MeshBasicMaterial({ color, clippingPlanes: CLIPG }), grp = new THREE.Group();
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, len - 0.3, 10), m); sh.position.y = (len - 0.3) / 2;
  const hd = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.6, 14), m); hd.position.y = len - 0.18;
  grp.add(sh, hd); grp.position.copy(a); grp.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return grp;
}
let sec = null, ysNow = -1;
function buildSection(ys) {   // 観測地点を通る東西の断面（上の断面図と同じ面）
  if (sec) { sys.remove(sec); sec.traverse(o => { if (o.geometry) o.geometry.dispose(); }); }
  sec = wall(ys, 0.62, 0.42);
  const a = xw(ys), b = xcd(ys), ar = new THREE.Group();
  ar.add(arrow3([b - 350, 1.25], [b - 90, 1.25], 0x1d4ed8), arrow3([b + 81, 0.5], [b - 9, 4.4], 0xea580c), arrow3([a - 153, 1.0], [a + 279, 279 / 180 + 1.1], 0xea580c));
  ar.position.z = 0.12; sec.add(ar);
  dash.position.z = Z(-ys); pole.position.z = Z(-ys);
}

// ---- 文字 ----
const tint = (L, c) => { L.el.style.color = c; return L; };
const lC1 = tint(v.label('寒気', [0, 0, 0]), '#1d4ed8'), lC2 = tint(v.label('寒気', [0, 0, 0]), '#1d4ed8'), lWm = tint(v.label('暖気', [0, 0, 0]), '#c2410c');
const lCF = tint(v.label('寒冷前線', [0, 0, 0]), '#1d4ed8'), lWF = tint(v.label('温暖前線', [0, 0, 0]), '#b91c1c');
const lCb = v.label('積乱雲', [0, 0, 0]), lNs = v.label('乱層雲', [0, 0, 0]), lRn = v.label('強い雨', [0, 0, 0], { sub: true }), lAs = v.label('高層雲', [0, 0, 0], { sub: true }), lCi = v.label('巻層雲・巻雲', [0, 0, 0], { sub: true });
const lSt = v.label('観測地点', [0, 0, 0], { accent: true });
const lEW = [v.label(SM ? '← 西' : '西', [0, 0, 0]), v.label(SM ? '東 →' : '東', [0, 0, 0])]; const lNo = v.label('北', [0, 0.1, -HZ - 0.9], { sub: true });
const l5 = v.label('5km', [-HX - 0.1, Y(5), HZ], { sub: true }); const l10 = v.label('10km', [-HX - 0.1, Y(10), HZ], { sub: true });
const hud = $('hud3d'); hud.style.display = '';
if (SM) { hud.style.fontSize = '11px'; hud.style.padding = '3px 6px'; hud.style.left = hud.style.top = '6px'; }
let hudKey = '';

// 動きを減らす設定の端末では止めておき、上の図を操作したときだけ、そのときの形に書きかえる
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
let liveUntil = performance.now() + 700;
if (RM) for (const e of ['input', 'change', 'click', 'pointermove']) (document.querySelector('.panel') || document).addEventListener(e, () => { liveUntil = performance.now() + 350; });
const still = () => RM && performance.now() > liveUntil;
let snap = null;
if (!RM) { v.cam.dist *= 1.4; v.cam.th -= 0.6; }   // 出だしだけ、カメラがゆっくり寄る
v.onFrame((t, dt) => {
  if (RM) t = 0.3;                                   // 雨つぶも止める
  const st = still() && snap ? snap : (snap = F.st()), xc = st.x0 + st.U * st.t, hide = st.quiz && !st.rev, ys = st.ys;
  if (ys !== ysNow) { ysNow = ys; buildSection(ys); }
  sys.position.x = (xc - GW / 2) * S; sys.visible = !hide;
  sideW(-xc); sideE(GW - xc);
  fixed.children.forEach(o => { if (o !== pole && o !== dash) o.visible = !hide; });
  // 真上から見るときは、地表の天気図が見えるように面と雲をうすくする
  const k = clamp((1.32 - v.cam.ph) / 0.35, 0, 1);
  warmSheet.material.opacity = 0.1 + 0.24 * k; coldSheet.material.opacity = 0.1 + 0.26 * k;
  cloudMats.forEach(m => { m.opacity = 0.28 + 0.72 * k; m.depthWrite = k > 0.9; });
  rainH(t, 1.5, 0.75); rainL(t, 0.7, 0.45);
  // 文字（断面図の線の上に置く。箱の外に出たら消す）
  const a = xw(ys), b = xcd(ys), zs = Z(-ys), wx = x => (xc + x - GW / 2) * S;
  const at = (L, x, z) => { const X = wx(x); L.at(X, Y(z), zs); L.show = !hide && Math.abs(X) < HX - 0.3; };
  const top = v.cam.ph > 1.1, cut = v.goal.ph > 1.1 ? HZ : zs + 0.03; CLIP[3].constant += (cut - CLIP[3].constant) * Math.min(1, dt * 5);
  drawPuffs(sys.position.x, (CLIP[3].constant) / S - YC);
  const zA = top ? Z(-Math.max(60, ys - 170)) : zs, far = SM ? 2.6 : 1.7, off = L => { if (Math.abs(L.p.x - XS3) < far) L.show = false; };   // 観測地点の名札と重なるときは、空気の名札をかくす
  at(lC1, b - 480, 4.2); at(lC2, a + 760, 1.7); at(lWm, (a + b) / 2, 5.6); 
  if (!hide) { const x1 = Math.min(wx(b - 480), SM ? 0.8 : 9); lC1.p.x = x1; lC1.show = x1 > (SM ? TX - 9.6 : 0.5 - HX);                        // 寒気の名札は、寒気の中で画面に入る所へ
    const x2 = Math.min(wx(a + 760), SM ? TX + 5.4 : HX - 1.2); lC2.p.x = x2; lC2.show = x2 > wx(a + 400); }
  [lC1, lC2, lWm].forEach(L => { L.p.z = zA; }); if (!top) off(lC2);
  // 前線の名札：地面の前線の、手前のはし（横からのときは断面の前線の真下）
  const sF = top ? 545 : ys + (Math.min(545, ys + 230) - ys) * clamp((v.cam.ph - 0.1) / 0.2, 0, 1), yF = top ? 0.1 : -1.0 * (1 - clamp((v.cam.ph - 0.1) / 0.2, 0, 1)) - 0.1;
  [[lCF, xcd(sF)], [lWF, xw(sF)]].forEach(([L, x]) => { const X = wx(x); L.at(X, yF, Z(-sF)); L.show = !hide && Math.abs(X) < HX - 0.3; });
  at(lCb, b + 290, 8.6); at(lNs, a + Rw(ys) / 2 - 10, 6.5); at(lRn, b - 20, 1.0); at(lAs, a + Rw(ys) + 205, 6.9); at(lCi, a + Rw(ys) + 240, 10.0); if (top) [lCb, lNs, lRn, lAs, lCi].forEach(L => { L.show = false; });
  if (st.quiz && !st.rev) lRn.show = false; off(lRn);
  lNo.show = top; l5.show = l10.show = !top; lSt.at(XS3, 1.75, zs);
  if (SM) { const y = top ? 0.1 : -2.5, z = top ? HZ + 2.1 : HZ; lEW[0].at(TX - 8.4, y, z); lEW[1].at(TX + 5.4, y, z); } else { lEW[0].at(-HX - 0.7, 0.4, 0); lEW[1].at(HX + 0.7, 0.4, 0); }
  const tm = $('sTime') ? $('sTime').textContent : '', wxs = $('sWx') ? $('sWx').textContent : '';
  const where = hide ? '' : (st.t < st.twf ? (SM ? '温暖前線の前（寒気の中）' : '温暖前線が近づく：観測地点は寒気の中') : (st.t < st.tcf ? (SM ? '暖気の中' : '温暖前線が通過：観測地点は暖気の中') : (SM ? '寒冷前線の後ろ（寒気の中）' : '寒冷前線が通過：観測地点は寒気の中')));
  const key = [tm, wxs, where, hide].join('|');
  if (key !== hudKey) {
    hudKey = key;
    hud.innerHTML = hide ? '<b style="font-size:14px">読み取り練習中</b><br>前線と雲はかくしています' + (SM ? '' : '<br><span style="font-size:11px;color:#64748b">「✔ 答えを見る」をおすと表示されます</span>')
      : '<b style="font-size:14px">' + tm + (SM ? '　' + wxs : '') + '</b><br>' + where + (SM ? '' : '<br>観測地点の天気：' + wxs + '<br><span style="font-size:11px;color:#64748b">高さは約100倍に強調（雲と前線面はモデル）</span>');
  }
});

// ---- 保険：速くスクロールしたとき、共通部品の「見えているか」の判定が古いままで絵が止まることがある。見えているのに描かれていなければ、ここから描く ----
{ let vis = true, n = 0, seen = -1; v.onFrame(() => { n++; });
  new IntersectionObserver(es => { vis = es[es.length - 1].isIntersecting; }).observe(v.el);
  (function watch(now) { requestAnimationFrame(watch); if (vis && n === seen) { try { v.step(now); } catch (e) { window.__err = String(e && e.stack || e); } } seen = n; })(performance.now()); }
