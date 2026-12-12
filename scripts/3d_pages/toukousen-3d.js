import { THREE, createView } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI, G = 120, L = 10, KM = 2;     // 画面の幅 L が 2km
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0.6, 0], dist: 19, th: 0.5, ph: 0.55 }, top: { tgt: [0, 0, 0], dist: 19, th: 0, ph: 1.45 }, side: { tgt: [0, 0.8, 0], dist: 18, th: 0, ph: 0.08 } },
  camRow: '#camRow', bg: 0xeef1f3, minDist: 6, maxDist: 50, shadows: false,
});
const { scene } = v;
const gs = (x, z, cx, cz, s, h) => h * Math.exp(-((x - cx) ** 2 + (z - cz) ** 2) / (2 * s * s));
const TER = {   // x, z は km（−1〜1）、高さは m
  one: ['1つの山', (x, z) => gs(x, z, 0, 0, 0.38, 400)],
  two: ['2つの山と、あいだの峠', (x, z) => gs(x, z, -0.42, 0.05, 0.3, 420) + gs(x, z, 0.45, -0.1, 0.26, 300)],
  steep: ['かたむきがちがう山', (x, z) => { const s = x < 0 ? 0.6 : 0.2; return 380 * Math.exp(-(x * x) / (2 * s * s) - (z * z) / (2 * 0.45 * 0.45)); }],
  valley: ['尾根と谷', (x, z) => Math.max(0, 300 * (0.5 - z * 0.5) * (1 + 0.55 * Math.cos(x * PI * 2.2)) * (0.6 + 0.4 * Math.exp(-x * x)))],
  crater: ['火口のある火山', (x, z) => { const r = Math.hypot(x, z); return 420 * Math.exp(-(r * r) / (2 * 0.42 * 0.42)) - 170 * Math.exp(-(r * r) / (2 * 0.1 * 0.1)); }],
};
$('ters').innerHTML = Object.entries(TER).map(([k, t], i) => '<button data-t="' + k + '"' + (i === 0 ? ' class="on"' : '') + '>' + t[0] + '</button>').join('');
let cur = 'one', Hm = new Float32Array((G + 1) * (G + 1)), VS = 1 / 200 * 1.6;   // m → 画面の高さ（少し強調）
const geo = new THREE.PlaneGeometry(L, L, G, G); geo.rotateX(-PI / 2);
geo.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array((G + 1) * (G + 1) * 3), 3));
const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 })); scene.add(mesh);
const cl = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0x7a4a22 })); scene.add(cl);
const clB = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0x4a2a10 })); scene.add(clB);
const sect = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xd6352b })); scene.add(sect);
const lA = v.label('A', [0, 0, 0], { accent: true }), lB = v.label('B', [0, 0, 0], { accent: true }), lTop = v.label('', [0, 0, 0]);
const RAMP = [[0, [0.78, 0.86, 0.7]], [0.35, [0.93, 0.9, 0.68]], [0.7, [0.85, 0.7, 0.5]], [1, [0.62, 0.45, 0.33]]];
const ramp = t => { for (let i = 1; i < RAMP.length; i++) if (t <= RAMP[i][0]) { const a = RAMP[i - 1], b = RAMP[i], k = (t - a[0]) / (b[0] - a[0]); return a[1].map((c, j) => c + (b[1][j] - c) * k); } return RAMP[3][1]; };
let flat = 1;
function terrain() {
  const f = TER[cur][1]; let mx = 0, mi = 0;
  for (let j = 0; j <= G; j++) for (let i = 0; i <= G; i++) { const h = Math.max(0, f((i / G - 0.5) * KM, (j / G - 0.5) * KM)); Hm[j * (G + 1) + i] = h; if (h > mx) { mx = h; mi = j * (G + 1) + i; } }
  return [mx, mi];
}
function update() {
  const step = +$('step').value, zs = +$('sec').value / 100; flat = +$('flat').value / 100;
  $('stepL').textContent = step + ' m ごと'; $('flatL').textContent = flat < 0.03 ? '地図（平面）' : flat > 0.97 ? '立体' : Math.round(flat * 100) + '%'; $('secL').textContent = '北から ' + (zs * KM).toFixed(2) + ' km';
  const [mx, mi] = terrain(), p = geo.attributes.position.array, c = geo.attributes.color.array, k = VS * flat;
  for (let n = 0; n <= (G + 1) * (G + 1) - 1; n++) { const h = Hm[n]; p[n * 3 + 1] = h * k; const col = ramp(Math.min(1, Math.floor(h / step) * step / 420)); c[n * 3] = col[0]; c[n * 3 + 1] = col[1]; c[n * 3 + 2] = col[2]; }
  geo.attributes.position.needsUpdate = true; geo.attributes.color.needsUpdate = true; geo.computeVertexNormals();
  // 等高線（マーチングスクエア）。5本ごとに太い線（計曲線）
  const seg = [], segB = [], X = i => (i / G - 0.5) * L, lift = 0.012;
  for (let lv = step, n = 1; lv < mx; lv += step, n++) { const out = n % 5 === 0 ? segB : seg;
    for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) {
      const a = Hm[j * (G + 1) + i], b = Hm[j * (G + 1) + i + 1], d = Hm[(j + 1) * (G + 1) + i], e = Hm[(j + 1) * (G + 1) + i + 1], pts = [];
      const cut = (h1, h2, x1, z1, x2, z2) => { if ((h1 < lv) !== (h2 < lv)) { const t = (lv - h1) / (h2 - h1); pts.push(X(x1 + (x2 - x1) * t), lv * k + lift, X(z1 + (z2 - z1) * t)); } };
      cut(a, b, i, j, i + 1, j); cut(b, e, i + 1, j, i + 1, j + 1); cut(e, d, i + 1, j + 1, i, j + 1); cut(d, a, i, j + 1, i, j);
      if (pts.length >= 6) out.push(...pts.slice(0, 6)); if (pts.length === 12) out.push(...pts.slice(6, 12));
    } }
  cl.geometry.dispose(); cl.geometry = new THREE.BufferGeometry(); cl.geometry.setAttribute('position', new THREE.Float32BufferAttribute(seg, 3));
  clB.geometry.dispose(); clB.geometry = new THREE.BufferGeometry(); clB.geometry.setAttribute('position', new THREE.Float32BufferAttribute(segB, 3));
  // 断面 A–B（東西の線）
  const j = Math.round(zs * G), prof = [], line = []; let pk = 0, pki = 0, maxSl = 0;
  for (let i = 0; i <= G; i++) { const h = Hm[j * (G + 1) + i]; prof.push(h); line.push(new THREE.Vector3(X(i), h * k + 0.03, X(j))); if (h > pk) { pk = h; pki = i; } if (i) maxSl = Math.max(maxSl, Math.abs(h - prof[i - 1]) / (KM * 1000 / G)); }
  sect.geometry.dispose(); sect.geometry = new THREE.BufferGeometry().setFromPoints(line);
  lA.at(X(0), prof[0] * k + 0.05, X(j)); lB.at(X(G), prof[G] * k + 0.05, X(j));
  lTop.at(X(mi % (G + 1)), mx * k + 0.1, X(Math.floor(mi / (G + 1)))); lTop.set('山頂 ' + Math.round(mx) + 'm');
  // 断面図
  const cv = $('cvP'), g = cv.getContext('2d'), W = cv.width, Hc = cv.height, m = 34, top = Math.ceil(Math.max(100, mx) / 100) * 100;
  g.clearRect(0, 0, W, Hc); g.fillStyle = '#fff'; g.fillRect(0, 0, W, Hc); g.font = '12px sans-serif'; g.textBaseline = 'middle';
  for (let h = 0; h <= top; h += step) { const y = Hc - m - h / top * (Hc - m - 14); g.strokeStyle = (h / step) % 5 === 0 ? '#c9b8a6' : '#ece6dd'; g.beginPath(); g.moveTo(m, y); g.lineTo(W - 8, y); g.stroke(); if (h % 100 === 0) { g.fillStyle = '#666'; g.textAlign = 'right'; g.fillText(h + 'm', m - 4, y); } }
  g.beginPath(); prof.forEach((h, i) => { const x = m + i / G * (W - m - 8), y = Hc - m - h / top * (Hc - m - 14); i ? g.lineTo(x, y) : g.moveTo(x, y); });
  g.lineTo(W - 8, Hc - m); g.lineTo(m, Hc - m); g.closePath(); g.fillStyle = 'rgba(214,53,43,.12)'; g.fill(); g.strokeStyle = '#d6352b'; g.lineWidth = 2; g.stroke(); g.lineWidth = 1;
  g.fillStyle = '#333'; g.textAlign = 'center'; g.fillText('A（西）', m + 16, Hc - 14); g.fillText('B（東）', W - 28, Hc - 14); g.fillText('断面図（A–B）', W / 2, Hc - 14);
  const deg = Math.atan(maxSl) * 180 / PI;
  $('big').textContent = Math.round(pk); $('sub').textContent = 'A–B の線の上で、いちばん高い所（A から東へ ' + (pki / G * KM).toFixed(2) + ' km）';
  $('sTop').textContent = Math.round(mx) + ' m'; $('sN').textContent = Math.max(0, Math.ceil(mx / step) - 1) + ' 本'; $('sSl').textContent = '約 ' + deg.toFixed(0) + '°（' + Math.round(maxSl * 100) + 'm上がる／100m進む）';
  $('resNote').innerHTML = '<strong>等高線の間がせまいほど、かたむきは急。</strong><br>等高線は、同じ高さの所をむすんだ線です。' + step + 'mごとに1本引いているので、線を1本またぐと高さが' + step + 'm変わります。「立体 ⇔ 地図」を動かすと、立体を真上からおしつぶしたものが地図の等高線だと分かります。<br>' + {
    one: '山頂のまわりを、等高線が輪になって囲みます。',
    two: '2つの山のあいだの低くなった所が「峠（鞍部）」です。等高線は、2つの輪の外側をひょうたんの形に囲みます。',
    steep: '東側は等高線の間がせまく（急）、西側は広い（ゆるやか）です。断面図の形とくらべてみましょう。',
    valley: '等高線が高い方へ食いこんでいる所が「谷」、低い方へ張り出している所が「尾根」です。',
    crater: '山頂のくぼ地（火口）では、内側ほど低くなる輪ができます。地形図では、くぼ地は内側に小さな線や矢印を付けて表します。',
  }[cur];
  window.SHARE = '等高線を3Dの山にして、断面図もかいてみた⛰️（山頂' + Math.round(mx) + 'm・等高線' + step + 'mごと）\n地図の読み方が見て分かる👇';
}
$('ters').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.t; $('ters').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); update(); });
['step', 'flat', 'sec'].forEach(id => $(id).addEventListener('input', update));
update();
