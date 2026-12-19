import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, line, burst, sprite, pop, popS } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { front: { tgt: [0, 2.6, 0], dist: 27, th: 0, ph: 0.12 }, persp: { tgt: [0, 2, 0], dist: 28, th: 0.5, ph: 0.45 }, top: { tgt: [0, 0, 1], dist: 28, th: 0, ph: 1.3 } },
  camRow: '#camRow', bg: 0xf1f0ec, minDist: 8, maxDist: 70,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(70, 70), mat(0xe9e5dc)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const X = s => (s - 50) * 0.2;   // 点数 0〜100 → 横の位置 −10〜10
const base = new THREE.Mesh(new THREE.BoxGeometry(21.5, 0.2, 2.2), mat(0xffffff)); base.position.y = 0.1; base.receiveShadow = true; scene.add(base);
scene.add(line([[-10, 0.21, 0.9], [10, 0.21, 0.9]], 0x22262b));
for (let s = 0; s <= 100; s += 10) { scene.add(line([[X(s), 0.21, 0.9], [X(s), 0.21, 1.1]], 0x22262b)); const t = sprite(String(s), { size: 0.5 }); t.position.set(X(s), 0.3, 1.55); scene.add(t); }
v.label('点数（点）', [10.9, 0.5, 1.4], { sub: true });
const G = new THREE.Group(), B = new THREE.Group(); scene.add(G, B);
const SETS = { a: ['山が真ん中にあるデータ', () => 55 + (Math.random() + Math.random() + Math.random() - 1.5) * 40], b: ['高い方にかたよったデータ', () => 96 - Math.pow(Math.random(), 1.6) * 62], c: ['ちらばりが大きいデータ', () => 8 + Math.random() * 88], d: ['はなれた値があるデータ', (i) => i < 2 ? 5 + Math.random() * 12 : 60 + (Math.random() + Math.random() - 1) * 26] };
$('sets').innerHTML = Object.entries(SETS).map(([k, s], i) => '<button data-k="' + k + '"' + (i ? '' : ' class="on"') + '>' + s[0] + '</button>').join('');
let cur = 'a', data = [], balls = [];
const med = a => a.length % 2 ? a[(a.length - 1) / 2] : (a[a.length / 2 - 1] + a[a.length / 2]) / 2;
function five(d) { const n = d.length, lo = d.slice(0, Math.floor(n / 2)), hi = d.slice(Math.ceil(n / 2)); return [d[0], med(lo), med(d), med(hi), d[n - 1]]; }
const BY = 4.6, BH = 1.3;
function gen() {
  A.stop(); const n = +$('n').value; data = Array.from({ length: n }, (_, i) => Math.max(0, Math.min(100, Math.round(SETS[cur][1](i))))).sort((p, q) => p - q);
  while (G.children.length) G.remove(G.children[0]); while (B.children.length) B.remove(B.children[0]); balls = [];
  const stack = {};
  data.forEach((s, i) => { const key = Math.round(s / 2); stack[key] = (stack[key] || 0) + 1; const m = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 12), mat(0x3f8fd8)); m.castShadow = true; m.userData = { x: X(s), y: 0.4 + (stack[key] - 1) * 0.4, i }; m.position.set(X(s) + (Math.random() - 0.5) * 3, 9 + Math.random() * 5, (Math.random() - 0.5) * 1.2); m.visible = false; G.add(m); balls.push(m); });
  info(false); play();
}
function play() {
  A.stop(); while (B.children.length) B.remove(B.children[0]);
  const order = balls.map((b, i) => i).sort(() => Math.random() - 0.5);
  order.forEach((bi, j) => { const b = balls[bi], from = b.position.clone().setY(9 + Math.random() * 4); b.material.color.setHex(0x3f8fd8); b.visible = false;
    A.run(0.85, k => { b.visible = true; b.position.set(from.x + (b.userData.x - from.x) * Math.min(1, k * 1.4), b.userData.y + (from.y - b.userData.y) * (1 - k), 0); }, { e: ease.bounce, delay: 0.15 + j * 0.06 }); });
  A.wait(0.5 + balls.length * 0.06 + 0.9, box);
}
function box() {
  const [mn, q1, m, q3, mx] = five(data), n = data.length;
  const mk = (x0, x1, color, op = 1) => { const g = new THREE.Mesh(new THREE.BoxGeometry(1, BH, 0.5), new THREE.MeshStandardMaterial({ color, transparent: op < 1, opacity: op, roughness: 0.7 })); g.position.set((x0 + x1) / 2, BY, 0); g.scale.x = Math.max(0.001, x1 - x0); g.castShadow = true; B.add(g); return g; };
  // ① 4等分に色分け ② 箱 ③ ひげ ④ 真ん中の線
  const quart = i => { const lo = Math.floor(n / 2); return i < Math.floor(lo / 2) ? 0 : i < lo ? 1 : i < Math.ceil(n / 2) ? -1 : i < Math.ceil(n / 2) + Math.floor(lo / 2) ? 2 : 3; };
  balls.forEach((b, i) => { const q = quart(i); A.run(0.4, k => b.scale.setScalar(1 + Math.sin(k * PI) * 0.6), { delay: i * 0.03, done: () => b.material.color.setHex(q < 0 ? 0xd6352b : [0x9aa3ad, 0xf0a23c, 0xf0a23c, 0x9aa3ad][q]) }); });
  const t0 = n * 0.03 + 0.5;
  const bx = mk(X(q1), X(q3), 0xf5c84c, 0.9); bx.scale.x = 0.001; A.run(0.8, k => { const a = X(m) + (X(q1) - X(m)) * k, b = X(m) + (X(q3) - X(m)) * k; bx.scale.x = Math.max(0.001, b - a); bx.position.x = (a + b) / 2; }, { delay: t0, e: ease.back });
  const wl = line([[X(q1), BY, 0], [X(q1), BY, 0]], 0x22262b), wr = line([[X(q3), BY, 0], [X(q3), BY, 0]], 0x22262b); B.add(wl, wr);
  A.run(0.7, k => { const a = X(q1) + (X(mn) - X(q1)) * k, b = X(q3) + (X(mx) - X(q3)) * k; wl.set([[X(q1), BY, 0], [a, BY, 0], [a, BY - 0.45, 0], [a, BY + 0.45, 0]]); wr.set([[X(q3), BY, 0], [b, BY, 0], [b, BY - 0.45, 0], [b, BY + 0.45, 0]]); }, { delay: t0 + 0.7, e: ease.out });
  const ml = new THREE.Mesh(new THREE.BoxGeometry(0.09, BH + 0.15, 0.56), mat(0xd6352b)); ml.position.set(X(m), BY, 0); ml.visible = false; B.add(ml);
  A.wait(t0 + 1.3, () => { pop(A, ml, 0.4);
    [[mn, '最小値'], [q1, '第1四分位数'], [m, '中央値'], [q3, '第3四分位数'], [mx, '最大値']].forEach(([val, name], i) => { const s = sprite(name + ' ' + val, { size: 0.5, bg: i === 2 ? '#d6352b' : 'rgba(255,255,255,.92)', color: i === 2 ? '#fff' : '#22262b' }); s.position.set(X(val), BY + (i % 2 ? 1.25 : 1.95) + (i === 2 ? 0.7 : 0), 0.3); B.add(s); popS(A, s, 0.35, i * 0.12); B.add(line([[X(val), BY + BH / 2 + 0.1, 0.3], [X(val), s.position.y - 0.3, 0.3]], 0x9aa3ad)); });
    info(true); burst(v, [X(m), BY + 1, 0.5], { n: 40, speed: 4 }); });
}
function info(done) {
  const [mn, q1, m, q3, mx] = five(data), n = data.length;
  $('nL').textContent = n + ' 人'; $('big').textContent = m; $('sub').textContent = SETS[cur][0] + '（' + n + '人）の中央値';
  $('sQ').textContent = q1 + ' 点 ／ ' + q3 + ' 点'; $('sR').textContent = (q3 - q1) + ' 点（' + q3 + ' − ' + q1 + '）'; $('sH').textContent = (mx - mn) + ' 点（' + mx + ' − ' + mn + '）';
  $('resNote').innerHTML = '<strong>データを小さい順にならべて4等分する3つの区切りが、四分位数です。箱の中には、真ん中のおよそ半分のデータが入ります。</strong><br>'
    + 'データ（小さい順）：' + data.join('、') + '<br>'
    + '・中央値（第2四分位数）：<b>' + m + '点</b>' + (n % 2 ? '（' + (n + 1) / 2 + '番目の値）' : '（' + n / 2 + '番目と' + (n / 2 + 1) + '番目の平均）') + '<br>'
    + '・第1四分位数：下の半分（' + Math.floor(n / 2) + '人）の中央値 ＝ <b>' + q1 + '点</b>　・第3四分位数：上の半分の中央値 ＝ <b>' + q3 + '点</b><br>'
    + '・四分位範囲 ＝ 第3四分位数 − 第1四分位数 ＝ <b>' + (q3 - q1) + '点</b>　・範囲 ＝ 最大値 − 最小値 ＝ ' + (mx - mn) + '点<br>'
    + '範囲は、はなれた値が1つあるだけで大きく変わります。四分位範囲は、はなれた値の影響を受けにくいのが特長です。<br><span style="font-size:12.5px">※ データは、その場で乱数から作った例です（実際のテストの結果ではありません）。データの数が奇数のとき、中央値は下の半分・上の半分のどちらにも入れません。</span>';
  window.SHARE = 'データの玉をならべると、箱ひげ図ができあがる📦\n四分位数と箱ひげ図を3Dの動きで確かめる👇';
}
$('sets').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.k; $('sets').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); gen(); });
$('n').addEventListener('input', gen); $('genBtn').addEventListener('click', gen); $('playBtn').addEventListener('click', play);
gen();
