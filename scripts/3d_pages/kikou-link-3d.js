import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, trail, line } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { front: { tgt: [0.5, 2.6, 0], dist: 19, th: 0, ph: 0.08 }, persp: { tgt: [0.5, 2.4, 0], dist: 20, th: 0.6, ph: 0.35 }, near: { tgt: [0, 2.4, 0], dist: 12, th: 0.3, ph: 0.2 } },
  camRow: '#camRow', bg: 0xeef1f3, minDist: 5, maxDist: 50,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), mat(0xdfe6d8)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const board = new THREE.Mesh(new THREE.BoxGeometry(13, 6.4, 0.3), mat(0xffffff)); board.position.set(0.5, 3.2, -0.5); board.receiveShadow = true; scene.add(board);
const G = new THREE.Group(); scene.add(G);
const bar = (color, z, w = 0.26) => { const m = new THREE.Mesh(new THREE.BoxGeometry(1, w, 0.14), mat(color)); m.castShadow = true; m.set = (p, q) => { m.position.set((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z); m.rotation.z = Math.atan2(q[1] - p[1], q[0] - p[0]); m.scale.x = Math.hypot(q[0] - p[0], q[1] - p[1]) + 0.26; }; G.add(m); return m; };
const pinM = (color = 0x22262b, r = 0.13) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.7, 16), mat(color)); m.rotation.x = PI / 2; m.set = p => m.position.set(p[0], p[1], 0.15); G.add(m); return m; };
const fixM = p => { const m = new THREE.Mesh(new THREE.ConeGeometry(0.34, 0.5, 3), mat(0x6b7280)); m.position.set(p[0], p[1] - 0.38, -0.2); G.add(m); };
const KIND = {
  slider: ['往復スライダクランク機構', '回転運動', '往復直線運動', '自動車のエンジンのピストン（逆向きに、往復を回転に変える）、空気入れのポンプ など'],
  rocker: ['てこクランク機構', '回転運動', 'ゆれ動く運動（揺動運動）', '自動車のワイパー、足ぶみミシン（逆向き） など'],
  para: ['平行クランク機構', '回転運動', '同じ向きの回転運動（向かい合う棒は、いつも平行）', '蒸気機関車の車輪をつなぐ棒、製図用のパンタグラフ など'],
  cam: ['カム機構', '回転運動', '往復直線運動（カムの形で、動き方を決められる）', '自動車のエンジンの弁を開け閉めする部分、からくり人形 など'],
};
$('kind').innerHTML = Object.entries(KIND).map(([k, d], i) => '<button data-k="' + k + '"' + (i ? '' : ' class="on"') + '>' + d[0] + '</button>').join('');
let kind = 'slider', th = 0, parts = null, tr = trail(0xd6352b, 900), tr2 = trail(0x3f8fd8, 900), mn = 0, mx = 0;
scene.add(tr, tr2);
const lblIn = v.label('入力（回す）', [0, 0, 0], { sub: true }), lblOut = v.label('出力', [0, 0, 0], { accent: true });
function build() {
  while (G.children.length) G.remove(G.children[0]); tr.clear(); tr2.clear(); mn = 1e9; mx = -1e9;
  const P = parts = {};
  if (kind === 'slider') { P.O = [-3, 2.4]; fixM(P.O); P.rail = new THREE.Mesh(new THREE.BoxGeometry(7, 0.12, 0.5), mat(0x9aa3ad)); P.rail.position.set(2.6, 1.98, 0.3); G.add(P.rail); P.crank = bar(0xe2574c, 0.1); P.rod = bar(0x3f8fd8, 0.28); P.sl = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.7, 0.6), mat(0x3f9d5a)); P.sl.castShadow = true; G.add(P.sl); P.p1 = pinM(); P.p2 = pinM(); P.p3 = pinM(); P.wheel = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, 0.12, 40), mat(0xf3d9a4)); P.wheel.rotation.x = PI / 2; P.wheel.position.set(-3, 2.4, -0.1); G.add(P.wheel); }
  if (kind === 'rocker' || kind === 'para') { P.A = [-2.2, 1.6]; P.D = kind === 'para' ? [1.8, 1.6] : [1.6, 1.6]; fixM(P.A); fixM(P.D); P.base = bar(0x9aa3ad, 0, 0.2); P.base.set(P.A, P.D); P.crank = bar(0xe2574c, 0.1); P.coup = bar(0x3f8fd8, 0.28); P.rock = bar(0x3f9d5a, 0.1); P.p1 = pinM(); P.p2 = pinM(); P.p3 = pinM(); P.p4 = pinM(); }
  if (kind === 'cam') { P.O = [0, 2.0]; fixM(P.O); P.cam = new THREE.Mesh(new THREE.CylinderGeometry(1.25, 1.25, 0.4, 48), mat(0xe2574c)); P.cam.rotation.x = PI / 2; P.cam.castShadow = true; G.add(P.cam); P.p1 = pinM(0x22262b, 0.16); P.fol = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.2, 0.6), mat(0x3f9d5a)); G.add(P.fol); P.stem = new THREE.Mesh(new THREE.BoxGeometry(0.3, 2.4, 0.3), mat(0x3f9d5a)); P.stem.castShadow = true; G.add(P.stem); [-0.45, 0.45].forEach(x => { const g = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.9, 0.5), mat(0x9aa3ad)); g.position.set(x, 5.2, 0.1); G.add(g); }); }
  info();
}
function pose() {
  const P = parts, c = Math.cos(th), s = Math.sin(th); let out, inp;
  if (kind === 'slider') { const r = 1.25, L = 4, B = [P.O[0] + r * c, P.O[1] + r * s], x = P.O[0] + r * c + Math.sqrt(L * L - r * r * s * s), C = [x, P.O[1]]; P.crank.set(P.O, B); P.rod.set(B, C); P.sl.position.set(x, P.O[1], 0.3); P.p1.set(P.O); P.p2.set(B); P.p3.set(C); P.wheel.rotation.y = th; out = C; inp = B; mn = Math.min(mn, x); mx = Math.max(mx, x); }
  if (kind === 'rocker' || kind === 'para') { const a = kind === 'para' ? 1.4 : 1.0, b = kind === 'para' ? 4.0 : 3.6, cc = kind === 'para' ? 1.4 : 2.3, B = [P.A[0] + a * c, P.A[1] + a * s]; let C;
    if (kind === 'para') C = [P.D[0] + a * c, P.D[1] + a * s]; else { const dx = P.D[0] - B[0], dy = P.D[1] - B[1], d = Math.hypot(dx, dy), k = (d * d + b * b - cc * cc) / (2 * d), h = Math.sqrt(Math.max(0, b * b - k * k)); C = [B[0] + dx / d * k - dy / d * h, B[1] + dy / d * k + dx / d * h]; }
    P.crank.set(P.A, B); P.coup.set(B, C); P.rock.set(P.D, C); P.p1.set(P.A); P.p2.set(B); P.p3.set(C); P.p4.set(P.D); out = C; inp = B; const ang = Math.atan2(C[1] - P.D[1], C[0] - P.D[0]) * 180 / PI; mn = Math.min(mn, ang); mx = Math.max(mx, ang); }
  if (kind === 'cam') { const e = 0.6, R = 1.25, cx = P.O[0] + e * c, cy = P.O[1] + e * s, y = cy + R; P.cam.position.set(cx, cy, 0.1); P.p1.set(P.O); P.fol.position.set(0, y + 0.1, 0.1); P.stem.position.set(0, y + 1.4, 0.1); out = [0, y + 2.6]; inp = [cx + R * 0.7 * c, cy + R * 0.7 * s]; mn = Math.min(mn, y); mx = Math.max(mx, y); }
  tr.push(out[0], out[1], 0.5); tr2.push(inp[0], inp[1], 0.5); lblOut.at(out[0], out[1] + 0.7, 0.5); lblIn.at(inp[0], inp[1] - 0.5, 0.5);
}
let turns = 0;
function info() {
  const d = KIND[kind], r2 = n => Math.round(n * 100) / 100, range = mx > mn ? (kind === 'rocker' || kind === 'para' ? (kind === 'para' ? '1回転（360°）' : 'ゆれのはば 約 ' + Math.round(mx - mn) + '°') : '動くはば ' + r2(mx - mn) + '（画面の長さ）') : '回すと出ます';
  $('big').textContent = d[0]; $('sub').textContent = d[1] + ' → ' + d[2];
  $('sI').textContent = d[1] + '（赤い棒・赤い円板）'; $('sO').textContent = range; $('sU').textContent = d[3];
  $('resNote').innerHTML = '<strong>' + d[0] + '：' + d[1] + 'を、' + d[2] + 'に変えるしくみです。</strong><br>'
    + { slider: '赤いクランクが1回転すると、緑のスライダは、レールの上を1往復します。スライダが動くはばは、クランクの長さの2倍です。逆に、スライダを往復させてクランクを回すこともできます（エンジンのピストンはこの向き）。',
        rocker: '4本の棒（固定した棒をふくむ）を、回転できるようにつないだものを<b>リンク機構</b>といいます。いちばん短い赤い棒（クランク）が1回転すると、緑の棒（てこ）は、決まったはんいでゆれ動きます。',
        para: '向かい合う棒の長さを同じにしたリンク機構です。赤い棒を回すと、緑の棒も同じ向きに同じ角度だけ回り、青い棒は、固定した棒といつも平行のまま動きます。',
        cam: '回転の中心からずらした円板（カム）を回すと、上にのっている緑の棒（従動節）が上下に動きます。カムの形を変えると、「ゆっくり上がって急に下がる」など、いろいろな動き方を作れます。' }[kind]
    + '<br>・使われている例：' + d[3] + '<br>赤い線が出力の点が通った道すじ、青い線が入力の点が通った道すじです。<br><span style="font-size:12.5px">※ 棒の長さは、動きが分かりやすいように決めた例です。身のまわりの製品では、目的に合わせて長さや形が設計されています。</span>';
  window.SHARE = d[0] + '：' + d[1] + 'を' + d[2].split('（')[0] + 'に変えるしくみ⚙️\nリンク機構とカム機構を3Dで動かして確かめる👇';
}
v.onFrame((t, dt) => { const sp = +$('speed').value; if (sp > 0) { th += dt * sp * 1.6; turns += dt * sp * 1.6; $('ang').value = Math.round((th * 180 / PI) % 360); if (turns > 2 * PI) { turns = 0; info(); } } pose(); $('angL').textContent = Math.round(((th * 180 / PI) % 360 + 360) % 360) + '°'; $('speedL').textContent = sp === 0 ? '止まっている' : '速さ ' + sp; });
$('kind').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; kind = b.dataset.k; $('kind').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); build(); G.scale.setScalar(0.6); A.stop(); A.run(0.5, k => G.scale.setScalar(0.6 + 0.4 * k), { e: ease.back }); if (+$('speed').value === 0) $('speed').value = 1; });
$('ang').addEventListener('input', () => { $('speed').value = 0; th = +$('ang').value * PI / 180; });
$('stopBtn').addEventListener('click', () => { $('speed').value = +$('speed').value > 0 ? 0 : 1; $('stopBtn').textContent = +$('speed').value > 0 ? '⏸ 止める' : '▶ 動かす'; });
build();
