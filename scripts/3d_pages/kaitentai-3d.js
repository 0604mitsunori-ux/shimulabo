import { THREE, createView } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 2, 0], dist: 15, th: 0.6, ph: 0.35 }, top: { tgt: [0, 2, 0], dist: 15, th: 0, ph: 1.45 }, side: { tgt: [0, 2, 0], dist: 14, th: 0, ph: 0.02 } },
  camRow: '#camRow', bg: 0xf3f1ea, minDist: 5, maxDist: 40,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.12 })); ground.rotation.x = -PI / 2; ground.position.y = -0.01; ground.receiveShadow = true; scene.add(ground);
const grid = new THREE.GridHelper(30, 30, 0xd8d3c6, 0xe6e2d8); grid.position.y = -0.005; scene.add(grid);
const axis = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 9, 8), new THREE.MeshBasicMaterial({ color: 0xd6352b })); axis.position.y = 3; scene.add(axis);
v.label('回転の軸 ℓ', [0, 7.6, 0], { accent: true });
const arc = n => Array.from({ length: n + 1 }, (_, i) => i / n);
// 形（軸からのきょり r, 高さ y の点を、ぐるっと一周ならべる）。a・b はスライダーの長さ
const SH = {
  rect: { name: '長方形', to: '円柱', a: ['半径になる辺', 3], b: ['高さになる辺', 5], pts: (a, b) => [[0, 0], [a, 0], [a, b], [0, b]],
    f: (a, b) => ['π×' + a + '²×' + b, '2π×' + a + '²＋2π×' + a + '×' + b] },
  tri: { name: '直角三角形', to: '円すい', a: ['底辺', 3], b: ['高さ', 4], pts: (a, b) => [[0, 0], [a, 0], [0, b]],
    f: (a, b) => ['π×' + a + '²×' + b + '÷3', 'π×' + a + '²＋π×' + a + '×' + Math.hypot(a, b).toFixed(2) + '（母線）'] },
  half: { name: '半円', to: '球', a: ['半径', 3], b: null, pts: a => arc(48).map(t => [a * Math.sin(t * PI), a - a * Math.cos(t * PI)]),
    f: a => ['4/3×π×' + a + '³', '4×π×' + a + '²'] },
  trap: { name: '台形', to: '円すい台', a: ['下の辺', 4], b: ['高さ', 4], pts: (a, b) => [[0, 0], [a, 0], [a / 2, b], [0, b]],
    f: (a, b) => ['大きい円すい − 小さい円すい', '上の辺は下の辺の半分（' + a / 2 + 'cm）'] },
  off: { name: '軸からはなれた長方形', to: '中があいた円柱（つつ）', a: ['外側の半径', 4], b: ['高さ', 4], pts: (a, b) => [[a / 2, 0], [a, 0], [a, b], [a / 2, b]],
    f: (a, b) => ['π×(' + a + '²−' + a / 2 + '²)×' + b, '内側の半径は外側の半分（' + a / 2 + 'cm）'] },
  circ: { name: '軸からはなれた円', to: 'ドーナツ形（トーラス）', a: ['円の半径', 1.5], b: ['軸から円の中心まで', 3.5], pts: (a, b) => arc(48).slice(0, 48).map(t => [Math.max(0, b + a * Math.cos(t * 2 * PI)), a + a * Math.sin(t * 2 * PI)]),
    f: (a, b) => ['円の面積 × 円の中心が動く長さ（2π×' + b + '）', '円周 × 円の中心が動く長さ'] },
};
let cur = 'rect', grp = null, K = 1, playing = false;
$('shapes').innerHTML = Object.entries(SH).map(([k, s], i) => '<button data-s="' + k + '"' + (i === 0 ? ' class="on"' : '') + '>' + s.name + '</button>').join('');
const fmat = new THREE.MeshStandardMaterial({ color: 0x8ec5e8, roughness: 0.7, side: THREE.DoubleSide });
const pmat = new THREE.MeshStandardMaterial({ color: 0xf2b880, roughness: 0.7, side: THREE.DoubleSide });
function dims() { const s = SH[cur]; let a = +$('da').value, b = s.b ? +$('db').value : 0; if (cur === 'circ' && b < a) { b = a; $('db').value = b; } return [a, b]; }
function profile() { const [a, b] = dims(); return SH[cur].pts(a, b); }
function build() {
  if (grp) { scene.remove(grp); grp.traverse(o => o.geometry && o.geometry.dispose()); }
  grp = new THREE.Group(); scene.add(grp);
  const P = profile(), [a, b] = dims(); const maxd = Math.max(...P.map(p => Math.max(p[0], p[1]))); const S = 4.6 / maxd;
  const pts = P.concat([P[0]]).map(p => new THREE.Vector2(p[0] * S, p[1] * S));
  const phi = Math.max(0.0001, K * 2 * PI);
  const lathe = new THREE.Mesh(new THREE.LatheGeometry(pts, Math.max(3, Math.round(96 * K)), 0, phi), fmat); lathe.castShadow = true; grp.add(lathe);
  const shape = new THREE.Shape(pts); const sg = new THREE.ShapeGeometry(shape);
  // 元の図形（回りはじめ）と、いま回っている面。LatheGeometry は角度0で +z の向きから回りはじめる
  [0, phi].forEach((ang, i) => { const m = new THREE.Mesh(sg, pmat); m.rotation.y = ang - PI / 2; m.castShadow = true; grp.add(m);
    const e = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts.map(p => new THREE.Vector3(p.x, p.y, 0))), new THREE.LineBasicMaterial({ color: 0x4a4f55 })); e.rotation.y = ang - PI / 2; grp.add(e); });
  // 計算（パップス・ギュルダンの定理：体積＝面積×重心が動く長さ、表面積＝辺の長さ×辺の中点が動く長さ）
  let A = 0, cx = 0, Sf = 0;
  for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length], cr = p[0] * q[1] - q[0] * p[1]; A += cr / 2; cx += (p[0] + q[0]) * cr / 6; Sf += 2 * PI * (p[0] + q[0]) / 2 * Math.hypot(q[0] - p[0], q[1] - p[1]); }
  cx = cx / A; A = Math.abs(A);
  let V = 2 * PI * Math.abs(cx) * A;
  if (cur === 'half') { V = 4 / 3 * PI * a ** 3; Sf = 4 * PI * a * a; }
  if (cur === 'circ') { V = PI * a * a * 2 * PI * b; Sf = 2 * PI * a * 2 * PI * b; }
  const s = SH[cur], f = s.f(a, b);
  $('daL').textContent = a + ' cm'; if (s.b) $('dbL').textContent = b + ' cm';
  $('kL').textContent = Math.round(K * 360) + '°';
  $('big').textContent = s.to; $('sub').textContent = s.name + '（' + s.a[0] + ' ' + a + 'cm' + (s.b ? '・' + s.b[0] + ' ' + b + 'cm' : '') + '）を、軸のまわりに1回転させてできる立体';
  $('sV').textContent = V.toFixed(2) + ' cm³'; $('sS').textContent = Sf.toFixed(2) + ' cm²'; $('sF').textContent = f[0];
  $('resNote').innerHTML = '<strong>' + s.name + ' → ' + s.to + '</strong><br>' + {
    rect: '軸に平行な辺が動いたあとが、円柱の側面になります。この辺を「母線」といいます。軸に垂直に切ると、切り口はどこでも同じ大きさの円です。',
    tri: 'ななめの辺（母線）が動いたあとが、円すいの側面になります。体積は、同じ底面・同じ高さの円柱の3分の1です。',
    half: '半円を直径のまわりに回すと球になります。体積は 4/3×π×半径³、表面積は 4×π×半径² です。',
    trap: '円すいを、底面に平行な平面で切って上を取りのぞいた形です。プリンやバケツの形です。',
    off: '図形が軸からはなれていると、まん中に穴があいた立体になります。トイレットペーパーのしんの形です。',
    circ: '円を、はなれた軸のまわりに回すとドーナツの形になります。体積は「円の面積×円の中心が1周する長さ」で求められます（高校で学ぶ考え方です）。',
  }[cur] + '<br>軸をふくむ平面で切ると、切り口は元の図形を軸で折り返した形になります。「横から」で確かめられます。';
  window.SHARE = s.name + 'を1回転させると「' + s.to + '」に🌀 体積は' + V.toFixed(1) + 'cm³\n平面の図形が回って立体になるのを3Dで👇';
}
function ui() { const s = SH[cur]; $('dims').innerHTML = [['da', s.a], ['db', s.b]].filter(x => x[1]).map(([id, d]) => '<div class="field"><div class="slider-head"><label for="' + id + '">' + d[0] + '</label><span class="val" id="' + id + 'L"></span></div><input type="range" id="' + id + '" min="1" max="6" step="0.5" value="' + d[1] + '"></div>').join('');
  $('dims').querySelectorAll('input').forEach(i => i.addEventListener('input', build)); }
$('shapes').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.s; $('shapes').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); ui(); K = 0; playing = true; $('playBtn').textContent = '❚❚ 止める'; build(); });
$('k').addEventListener('input', () => { K = $('k').value / 360; playing = false; $('playBtn').textContent = '▶ 回す'; build(); });
$('playBtn').onclick = () => { if (K >= 1) K = 0; playing = !playing; $('playBtn').textContent = playing ? '❚❚ 止める' : '▶ 回す'; };
v.onFrame((t, dt) => { if (!playing) return; K = Math.min(1, K + dt / 4); $('k').value = Math.round(K * 360); build(); if (K >= 1) { playing = false; $('playBtn').textContent = '↺ もう一度'; } });
ui(); K = 0; build(); setTimeout(() => { playing = true; $('playBtn').textContent = '❚❚ 止める'; }, 700);
