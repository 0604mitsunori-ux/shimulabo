import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0, 0], dist: 60, th: 0.5, ph: 0.6 }, top: { tgt: [0, 0, 0], dist: 60, th: 0, ph: 1.45 }, low: { tgt: [0, 1, 0], dist: 40, th: 1.2, ph: 0.12 } },
  camRow: '#camRow', bg: 0xe6ece4, minDist: 4, maxDist: 400, shadows: false,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), mat(0xdfe4dc)); ground.rotation.x = -PI / 2; ground.position.y = -0.03; scene.add(ground);
const grid = new THREE.GridHelper(400, 40, 0xc9cec6, 0xc9cec6); grid.position.y = -0.02; scene.add(grid);   // 10mごと
// コート：長さ（x方向）×幅（z方向）m。lines は [x1,z1,x2,z2]、circ は [cx,cz,r,a0,a1]、net は [高さ, はば]
const rect = (x0, z0, x1, z1) => [[x0, z0, x1, z0], [x1, z0, x1, z1], [x1, z1, x0, z1], [x0, z1, x0, z0]];
const both = f => [...f(1), ...f(-1)];
const CT = {
  basket: { name: 'バスケットボール', len: 28, wid: 15, col: 0xd9a86a, note: 'リングの高さは3.05m（ミニバスケットボールは2.60m）。', lines: [[0, -7.5, 0, 7.5], ...both(s => rect(s * 14, -2.45, s * 8.2, 2.45))], circ: [[0, 0, 1.8, 0, 2 * PI], [8.2, 0, 1.8, PI / 2, PI * 1.5], [-8.2, 0, 1.8, -PI / 2, PI / 2], [12.425, 0, 6.75, PI * 0.5 + 0.22, PI * 1.5 - 0.22], [-12.425, 0, 6.75, -PI / 2 + 0.22, PI / 2 - 0.22]], hoop: 3.05 },
  volley: { name: 'バレーボール（6人制）', len: 18, wid: 9, col: 0xe6b98a, note: 'ネットの高さは、一般男子2.43m・一般女子2.24m。中学生は男子2.30m・女子2.15m、小学生は2.00m。', lines: [[0, -4.5, 0, 4.5], [3, -4.5, 3, 4.5], [-3, -4.5, -3, 4.5]], net: [2.43, 9.5] },
  badminton: { name: 'バドミントン', len: 13.4, wid: 6.1, col: 0x6fae8a, note: 'ネットの高さは、中央1.524m・両はし1.55m。シングルスは内がわの線（幅5.18m）を使います。', lines: [[0, -3.05, 0, 3.05], [1.98, -3.05, 1.98, 3.05], [-1.98, -3.05, -1.98, 3.05], [5.94, -3.05, 5.94, 3.05], [-5.94, -3.05, -5.94, 3.05], [-6.7, 2.59, 6.7, 2.59], [-6.7, -2.59, 6.7, -2.59], [1.98, 0, 6.7, 0], [-1.98, 0, -6.7, 0]], net: [1.55, 6.1] },
  tennis: { name: 'テニス', len: 23.77, wid: 10.97, col: 0x5a9bc8, note: 'ネットの高さは、中央0.914m・両はし1.07m。シングルスは内がわの線（幅8.23m）を使います。', lines: [[0, -5.485, 0, 5.485], [-11.885, 4.115, 11.885, 4.115], [-11.885, -4.115, 11.885, -4.115], [6.4, -4.115, 6.4, 4.115], [-6.4, -4.115, -6.4, 4.115], [-6.4, 0, 6.4, 0]], net: [1.07, 10.97] },
  handball: { name: 'ハンドボール', len: 40, wid: 20, col: 0x7fb6d8, note: 'ゴールは幅3m・高さ2m。ゴールエリア（6mライン）の中には、ゴールキーパーしか入れません。', lines: [[0, -10, 0, 10], [14, -1.5, 14, 1.5], [-14, -1.5, -14, 1.5]], circ: [[20, 1.5, 6, PI / 2, PI], [20, -1.5, 6, PI, PI * 1.5], [-20, 1.5, 6, 0, PI / 2], [-20, -1.5, 6, -PI / 2, 0]] },
  soccer: { name: 'サッカー', len: 105, wid: 68, col: 0x6fae5a, note: '大きさは、長さ90〜120m・幅45〜90mの間で決められ、国際試合などでは105m×68mが使われます。小学生の8人制は68m×50mがめやすです。ゴールは幅7.32m・高さ2.44m。', lines: [[0, -34, 0, 34], ...both(s => rect(s * 52.5, -20.16, s * 36, 20.16)), ...both(s => rect(s * 52.5, -9.16, s * 47, 9.16))], circ: [[0, 0, 9.15, 0, 2 * PI]] },
  takkyu: { name: '卓球台', len: 2.74, wid: 1.525, col: 0x2f6fa8, note: '台の高さは76cm、ネットの高さは15.25cm。コートというより「台」ですが、大きさをくらべるために入れてあります。', lines: [[0, -0.7625, 0, 0.7625], [-1.37, 0, 1.37, 0]], net: [0.1525, 1.83], lift: 0.76 },
};
$('courts').innerHTML = Object.entries(CT).map(([k, c], i) => '<button data-k="' + k + '"' + (i === 0 ? ' class="on"' : '') + '>' + c.name.replace(/（.*/, '') + '</button>').join('');
$('cmp').innerHTML = '<option value="">（くらべない）</option>' + Object.entries(CT).map(([k, c]) => '<option value="' + k + '">' + c.name + '</option>').join('') + '<option value="room">教室（約8m×8m・例）</option><option value="pool">25mプール（25m×13m・6コースの例）</option>';
const EX = { room: { name: '教室', len: 8, wid: 8, col: 0xe9d9b8, lines: [] }, pool: { name: '25mプール', len: 25, wid: 13, col: 0x8fd0e8, lines: [1, 2, 3, 4, 5].map(i => [-12.5, -6.5 + i * 13 / 6, 12.5, -6.5 + i * 13 / 6]) } };
function court(c, ghost) {
  const g = new THREE.Group(), y = (c.lift || 0);
  const fl = new THREE.Mesh(new THREE.BoxGeometry(c.len, 0.04, c.wid), mat(ghost ? 0xffffff : c.col, { transparent: ghost, opacity: ghost ? 0.25 : 1, depthWrite: !ghost })); fl.position.y = y + (ghost ? 0.03 : 0); g.add(fl);
  const pts = []; const L = (a, b, cc, d) => pts.push(a, y + 0.05, b, cc, y + 0.05, d);
  rect(-c.len / 2, -c.wid / 2, c.len / 2, c.wid / 2).forEach(l => L(...l)); (c.lines || []).forEach(l => L(...l));
  (c.circ || []).forEach(([cx, cz, r, a0, a1]) => { const n = 40; for (let i = 0; i < n; i++) { const a = a0 + (a1 - a0) * i / n, b = a0 + (a1 - a0) * (i + 1) / n; L(cx + r * Math.cos(a), cz + r * Math.sin(a), cx + r * Math.cos(b), cz + r * Math.sin(b)); } });
  const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); g.add(new THREE.LineSegments(bg, new THREE.LineBasicMaterial({ color: ghost ? 0xd6352b : 0xffffff })));
  if (c.net && !ghost) { const n = new THREE.Mesh(new THREE.BoxGeometry(0.04, Math.min(1, c.net[0]), c.net[1]), mat(0xffffff, { transparent: true, opacity: 0.6 })); n.position.y = y + c.net[0] - Math.min(1, c.net[0]) / 2; g.add(n); for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, c.net[0], 8), mat(0x55606a)); p.position.set(0, y + c.net[0] / 2, s * c.net[1] / 2); g.add(p); } }
  if (c.hoop && !ghost) for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, c.hoop, 8), mat(0x55606a)); p.position.set(s * (c.len / 2 + 0.6), c.hoop / 2, 0); const b = new THREE.Mesh(new THREE.BoxGeometry(0.05, 1.05, 1.8), mat(0xffffff)); b.position.set(s * (c.len / 2 - 1.2), c.hoop + 0.4, 0); const r = new THREE.Mesh(new THREE.TorusGeometry(0.225, 0.02, 8, 24), mat(0xe2622a)); r.rotation.x = PI / 2; r.position.set(s * (c.len / 2 - 1.575), c.hoop, 0); const arm = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.08, 0.08), mat(0x55606a)); arm.position.set(s * (c.len / 2 - 0.3), c.hoop, 0); g.add(p, b, r, arm); }
  if (c.lift) for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.06, c.lift, 0.06), mat(0x55606a)); p.position.set(sx * (c.len / 2 - 0.2), c.lift / 2, sz * (c.wid / 2 - 0.2)); g.add(p); }
  return g;
}
const person = h => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.CapsuleGeometry(h * 0.13, h * 0.5, 4, 10), mat(0xd9644a)); b.position.y = h * 0.42; const hd = new THREE.Mesh(new THREE.SphereGeometry(h * 0.085, 14, 10), mat(0xf0c9a0)); hd.position.y = h * 0.9; g.add(b, hd); return g; };
let cur = 'basket', grp = null; const lN = v.label('', [0, 0, 0], { accent: true }), lP = v.label('人（1.5m）', [0, 0, 0], { sub: true }), lG = v.label('', [0, 0, 0]);
function build(move) {
  if (grp) scene.remove(grp); grp = new THREE.Group(); scene.add(grp);
  const c = CT[cur], k = $('cmp').value, o = k ? (CT[k] || EX[k]) : null;
  grp.add(court(c)); if (o && k !== cur) { const g = court(o, true); g.position.y = (c.lift || 0); grp.add(g); lG.set(o.name.replace(/（.*/, '') + ' ' + o.len + '×' + o.wid + 'm'); lG.at(-o.len / 2, 0.6 + (c.lift || 0), -o.wid / 2); lG.show = true; } else lG.show = false;
  const p = person(1.5); p.position.set(c.len / 2 + (c.lift ? 0.6 : 1.2), 0, c.wid / 2 * 0.5); grp.add(p); lP.at(p.position.x, 2, p.position.z);
  lN.set(c.name.replace(/（.*/, '') + ' ' + c.len + '×' + c.wid + 'm'); lN.at(0, (c.net ? c.net[0] : 0) + (c.lift || 0) + (c.hoop ? 1 : 0.8), 0);
  if (move) { const big = Math.max(c.len, o ? o.len : 0); for (const q of ['persp', 'top']) v.views[q].dist = 8 + big * 1.9; v.views.low.dist = 6 + big * 1.3; v.views.low.tgt[1] = Math.min(1, big / 20); const on = document.querySelector('#camRow button.on'); v.setView(on ? on.dataset.v : 'persp'); }
  const A = c.len * c.wid, fa = x => x >= 100 ? Math.round(x).toLocaleString() : (Math.round(x * 100) / 100).toString();
  $('big').textContent = c.len + ' × ' + c.wid; $('sub').textContent = c.name + 'の大きさ（長さ × 幅）';
  $('sA').textContent = fa(A) + ' m²'; $('sR').textContent = '約 ' + (A / 64 >= 10 ? Math.round(A / 64) : (A / 64).toFixed(1)) + ' 個分'; $('sC').textContent = o && k !== cur ? (A / (o.len * o.wid) >= 1 ? '約 ' + (A / (o.len * o.wid)).toFixed(1) + ' 倍' : '約 ' + (o.len * o.wid / A).toFixed(1) + ' 分の1') + '（' + o.name.replace(/（.*/, '') + ' ' + fa(o.len * o.wid) + ' m²）' : '—（くらべる相手をえらぶ）';
  $('resNote').innerHTML = '<strong>' + c.name + '：' + c.len + 'm × ' + c.wid + 'm ＝ ' + fa(A) + ' m²。</strong><br>' + c.note + '<br>教室（たて8m×横8m＝64m²の例）で数えると、約' + (A / 64 >= 10 ? Math.round(A / 64) : (A / 64).toFixed(1)) + '個分の広さです。' + (o && k !== cur ? '<br><span style="color:#d6352b;font-weight:800">赤い線</span>は' + o.name + '（' + o.len + 'm×' + o.wid + 'm）。面積は ' + fa(o.len * o.wid) + ' m² です。' : '') + '<br><b>体育館で場をつくるとき</b>：バスケットボールコート1面（28×15m）の中に、バレーボールコート（18×9m）は1面、バドミントンコート（13.4×6.1m）は横向きに4面まで線をかけます（まわりの安全なすき間は別に必要です）。<br><span style="font-size:12.5px">※ 一般（大人）の公式の大きさです。小学生・中学生の大会や授業では、小さいコートを使うことがあります。地面の線は10mごと。</span>';
  window.SHARE = c.name.replace(/（.*/, '') + 'のコートは' + c.len + 'm×' + c.wid + 'm（' + fa(A) + 'm²）🏟️\nいろいろなコートの大きさを3Dで重ねてくらべる👇';
}
$('courts').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.k; $('courts').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); build(true); });
$('cmp').addEventListener('input', () => build(true));
build(true);
