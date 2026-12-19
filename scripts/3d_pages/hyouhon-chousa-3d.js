import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, line, burst, sprite } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI, N = 1000;
const v = createView($('view'), {
  views: { persp: { tgt: [1, 2, 0], dist: 30, th: 0.35, ph: 0.5 }, top: { tgt: [1, 0, 1], dist: 30, th: 0, ph: 1.4 }, plot: { tgt: [1, 1.5, 7], dist: 20, th: 0, ph: 0.25 } },
  camRow: '#camRow', bg: 0xf1f0ec, minDist: 7, maxDist: 70,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(70, 70), mat(0xe9e5dc)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
// 箱（母集団 1000 こ）
const BX = -7, BW = 5.4, BH = 4.6;
const jar = new THREE.Mesh(new THREE.BoxGeometry(BW + 0.3, BH + 0.3, BW + 0.3), new THREE.MeshStandardMaterial({ color: 0xbfe0ee, transparent: true, opacity: 0.22, roughness: 0.2, depthWrite: false })); jar.position.set(BX, BH / 2 + 0.15, 0); scene.add(jar);
jar.add(new THREE.LineSegments(new THREE.EdgesGeometry(jar.geometry), new THREE.LineBasicMaterial({ color: 0x6b7280 })));
const pop = new THREE.InstancedMesh(new THREE.SphereGeometry(0.17, 10, 8), new THREE.MeshStandardMaterial({ roughness: 0.6 }), N); scene.add(pop);
const home = [], isRed = [], C = new THREE.Color(), M = new THREE.Matrix4();
for (let i = 0; i < N; i++) { home.push([BX + (Math.random() - 0.5) * BW, 0.3 + Math.random() * BH, (Math.random() - 0.5) * BW]); M.makeTranslation(...home[i]); pop.setMatrixAt(i, M); }
v.label('箱の中：全部で 1000 こ（母集団）', [BX, BH + 1.2, 0], { sub: true });
// 取り出した玉をならべる皿（標本）
const TX = 4.5, tray = new THREE.Mesh(new THREE.BoxGeometry(8.4, 0.2, 8.4), mat(0xffffff)); tray.position.set(TX, 0.1, -1.5); tray.receiveShadow = true; scene.add(tray);
const lblT = v.label('取り出した玉（標本）', [TX, 0.9, -6.2], { sub: true });
const sm = Array.from({ length: 100 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.3, 14, 10), new THREE.MeshStandardMaterial({ roughness: 0.5 })); m.castShadow = true; m.visible = false; scene.add(m); return m; });
// 推定した数をならべる数直線（0〜1000）
const PZ = 6.2, PX = x => -9 + x / N * 20;
scene.add(line([[PX(0), 0.05, PZ], [PX(N), 0.05, PZ]], 0x22262b));
for (let x = 0; x <= N; x += 100) { scene.add(line([[PX(x), 0.05, PZ], [PX(x), 0.05, PZ + 0.25]], 0x22262b)); const s = sprite(String(x), { size: 0.5 }); s.position.set(PX(x), 0.3, PZ + 0.8); scene.add(s); }
v.label('推定した赤玉の数（1回ごとに点を置く）', [0, 0.6, PZ + 1.8], { sub: true });
const truth = new THREE.Mesh(new THREE.BoxGeometry(0.08, 3.4, 0.08), mat(0x3f9d5a)); scene.add(truth); const lblTr = v.label('本当の数', [0, 3.8, PZ], { sub: true });
const dots = new THREE.Group(); scene.add(dots);
let red = 300, est = [], stack = {}, lastX = null, lastN = 0;
function fill() { red = Math.round(+$('p').value / 100 * N); const idx = Array.from({ length: N }, (_, i) => i).sort(() => Math.random() - 0.5); for (let i = 0; i < N; i++) isRed[idx[i]] = i < red; for (let i = 0; i < N; i++) pop.setColorAt(i, C.setHex(isRed[i] ? 0xe2574c : 0xf7f5ef)); pop.instanceColor.needsUpdate = true; reset(); }
function reset() { A.stop(); est = []; stack = {}; lastX = null; while (dots.children.length) dots.remove(dots.children[0]); sm.forEach(m => m.visible = false); info(); }
function info() {
  const n = +$('n').value, hide = $('hide').checked, mean = est.length ? est.reduce((s, x) => s + x, 0) / est.length : 0;
  truth.visible = lblTr.show = !hide; truth.position.set(PX(red), 1.7, PZ); lblTr.at(PX(red), 3.8, PZ);
  $('pL').textContent = hide ? '？？（かくしています）' : $('p').value + ' %（' + red + ' こ）'; $('nL').textContent = n + ' こ';
  $('big').textContent = lastX == null ? '−' : '約 ' + Math.round(N * lastX / lastN); $('sub').textContent = lastX == null ? '「取り出す」をおすと、箱から玉を取り出して、赤玉の数を推定します' : '箱の中の赤玉の数の推定（1000 × ' + lastX + '/' + lastN + '）';
  $('sS').textContent = lastX == null ? '−' : lastX + ' / ' + lastN + ' こ（' + (lastX / lastN * 100).toFixed(1) + '%）'; $('sE').textContent = est.length ? est.length + ' 回の平均 約 ' + Math.round(mean) + ' こ（' + Math.min(...est) + '〜' + Math.max(...est) + '）' : '−'; $('sT').textContent = hide ? '？？（チェックを外すと出ます）' : red + ' こ';
  $('resNote').innerHTML = '<strong>全部を調べるかわりに、一部（標本）を取り出して調べ、全体（母集団）の様子を推定するのが標本調査です。</strong><br>'
    + (lastX == null ? '' : '取り出した ' + lastN + ' この中に、赤玉は ' + lastX + ' こありました。箱の中でも同じ割合だと考えると、赤玉の数は 1000 × ' + lastX + '/' + lastN + ' ＝ <b>約 ' + Math.round(N * lastX / lastN) + ' こ</b>と推定できます。<br>')
    + '取り出すたびに、推定の値は少しずつちがいます。下の数直線の点のちらばりを見てください。<b>取り出す数を多くするほど、点が本当の数の近くに集まります</b>。<br>'
    + '大事なのは、かたよりなく取り出すこと（<b>無作為に抽出する</b>）です。上の方の玉だけを取ると、正しく推定できないことがあります。<br><span style="font-size:12.5px">※ 玉は、乱数を使って、1000 この中からかたよりなくえらんでいます。同じ玉を2度えらぶことはありません。</span>';
  window.SHARE = '1000この玉から' + n + 'こだけ取り出して、赤玉の数を当てる🔴\n標本調査を3Dの実験で確かめる👇';
}
function draw1(fast) {
  const n = +$('n').value, pick = Array.from({ length: N }, (_, i) => i).sort(() => Math.random() - 0.5).slice(0, n), x = pick.filter(i => isRed[i]).length, cols = n <= 10 ? 5 : n <= 30 ? 6 : 10, gap = n <= 30 ? 1.1 : 0.78, sc = n <= 30 ? 1.2 : 0.95;
  lastX = x; lastN = n; const e = Math.round(N * x / n); est.push(e);
  const order = pick.slice().sort((p, q) => isRed[q] - isRed[p]);
  sm.forEach((m, j) => { m.visible = false; if (j >= n) return; const i = order[j], from = new THREE.Vector3(...home[i]), to = new THREE.Vector3(TX + (j % cols - (cols - 1) / 2) * gap, 0.2 + 0.3 * sc, -1.5 + (Math.floor(j / cols) - (Math.ceil(n / cols) - 1) / 2) * gap);
    m.material.color.setHex(isRed[i] ? 0xe2574c : 0xf7f5ef); m.scale.setScalar(sc);
    if (fast) { m.visible = true; m.position.copy(to); return; }
    A.run(0.75, k => { m.visible = true; m.position.lerpVectors(from, to, k); m.position.y += Math.sin(k * PI) * 4.5; }, { e: ease.io, delay: j * (n > 30 ? 0.012 : 0.04) }); });
  const key = Math.round(e / 20), h = stack[key] = (stack[key] || 0) + 1, d = new THREE.Mesh(new THREE.SphereGeometry(0.22, 14, 10), mat(0x2c6b86)); d.castShadow = true; dots.add(d);
  const tx = PX(e), ty = 0.25 + (h - 1) * 0.42, delay = fast ? 0 : n * (n > 30 ? 0.012 : 0.04) + 0.8; d.visible = false;
  A.run(0.6, k => { d.visible = true; d.position.set(tx, ty + (1 - k) * 6, PZ); }, { e: ease.bounce, delay, done: () => { info(); if (!fast) burst(v, [tx, ty + 0.5, PZ], { n: 20, speed: 3 }); } });
}
$('drawBtn').addEventListener('click', () => { A.stop(); draw1(false); }); $('draw10Btn').addEventListener('click', () => { A.stop(); for (let i = 0; i < 10; i++) A.wait(i * 0.18, () => draw1(true)); });
$('resetBtn').addEventListener('click', reset); $('p').addEventListener('input', fill); $('n').addEventListener('input', reset); $('hide').addEventListener('change', info);
fill(); A.wait(0.7, () => draw1(false));
