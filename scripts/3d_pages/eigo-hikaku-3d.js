import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, burst, sprite } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { front: { tgt: [0, 2, 0], dist: 21, th: 0, ph: 0.2 }, persp: { tgt: [0, 1.6, 0], dist: 23, th: 0.5, ph: 0.45 }, top: { tgt: [0, 0, 0], dist: 24, th: 0, ph: 1.35 } },
  camRow: '#camRow', bg: 0xeef1f3, minDist: 6, maxDist: 60,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(70, 50), mat(0xdfe6d8)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const WHO = [['Ken', 'ケン', 0x3f8fd8, 'a'], ['Emi', 'エミ', 0xe2574c, 'b'], ['Tom', 'トム', 0x3f9d5a, 'c']], PX = [-4, 0, 4];
// [原級, 比較級, 最上級, 日本語, 単位を作る関数, つくり方]
const ADJ = {
  tall: ['tall', 'taller', 'the tallest', '背が高い', x => 130 + x * 5 + ' cm', 'er / est をつける'],
  fast: ['fast', 'faster', 'the fastest', '足が速い', x => '50m ' + (11.5 - x * 0.45).toFixed(1) + ' 秒', 'er / est をつける'],
  busy: ['busy', 'busier', 'the busiest', 'いそがしい', x => '宿題 ' + x + ' さつ', 'y を i に変えて er / est をつける'],
  popular: ['popular', 'more popular', 'the most popular', '人気がある', x => x * 3 + ' 票', '長い語は、前に more / most を置く'],
};
$('adj').innerHTML = Object.entries(ADJ).map(([k, a], i) => '<button data-k="' + k + '"' + (i ? '' : ' class="on"') + '>' + a[0] + '（' + a[3] + '）</button>').join('');
const P = WHO.map((w, i) => { const g = new THREE.Group(), b = new THREE.Mesh(new THREE.CapsuleGeometry(0.42, 1.0, 4, 14), mat(w[2])); b.position.y = 1.0; b.castShadow = true; const h = new THREE.Mesh(new THREE.SphereGeometry(0.4, 18, 14), mat(0xf2c9a0)); h.position.y = 2.15; h.castShadow = true; g.add(b, h); g.position.x = PX[i]; scene.add(g);
  const stack = new THREE.Group(); scene.add(stack); const lbl = v.label('', [PX[i], 0, 0], { sub: true }); return { g, stack, lbl, val: 5, show: 5, run: 0 }; });
const crown = new THREE.Group(); { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.3, 0.28, 5, 1, true), new THREE.MeshStandardMaterial({ color: 0xf5c84c, side: THREE.DoubleSide, metalness: 0.4, roughness: 0.3 })); crown.add(c); for (let i = 0; i < 5; i++) { const t = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.26, 6), c.material); t.position.set(Math.cos(i / 5 * 2 * PI) * 0.32, 0.26, Math.sin(i / 5 * 2 * PI) * 0.32); crown.add(t); } scene.add(crown); }
const goalL = new THREE.Mesh(new THREE.BoxGeometry(11, 0.03, 0.15), mat(0xd6352b)); goalL.position.set(0, 0.03, 7); scene.add(goalL);
let adj = 'tall', sent = '', crownY = 9, top = -1;
const bookM = [0xf0a23c, 0x5aa9a3, 0xd45c9c, 0x7b61c9], vals = () => P.map(p => p.val);
function stacks() { P.forEach((p, i) => { while (p.stack.children.length) p.stack.remove(p.stack.children[0]); const n = Math.round(p.show);
  if (adj === 'busy') for (let j = 0; j < n; j++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.16, 0.66), mat(bookM[j % 4])); m.position.set(PX[i] + 1.1, 0.09 + j * 0.17, 0.2); m.rotation.y = (j % 3 - 1) * 0.12; m.castShadow = true; p.stack.add(m); }
  if (adj === 'popular') for (let j = 0; j < n * 3; j++) { const s = sprite('❤', { size: 0.34, color: '#e2574c' }); s.position.set(PX[i] + 1.0 + (j % 3) * 0.36, 0.3 + Math.floor(j / 3) * 0.36, 0.2); p.stack.add(s); } }); }
v.onFrame((t, dt) => { P.forEach((p, i) => { p.show += (p.val - p.show) * Math.min(1, dt * 6); const h = adj === 'tall' ? (130 + p.show * 5) / 155 : 1; p.g.scale.set(1, h, 1); p.g.position.z = p.run; p.g.position.y = p.run > 0.01 && p.run < 6.99 ? Math.abs(Math.sin(t * 14 + i)) * 0.18 : 0; p.lbl.at(PX[i], 2.75 * h + 0.5, p.run); });
  crown.visible = top >= 0; if (top >= 0) { const h = adj === 'tall' ? (130 + P[top].show * 5) / 155 : 1; crown.position.set(PX[top], 2.62 * h + crownY, P[top].run); crown.rotation.y = t; } });
function speak() { if (!('speechSynthesis' in window)) return; try { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(sent); u.lang = 'en-US'; u.rate = 0.85; speechSynthesis.speak(u); } catch (e) {} }
function info() {
  const a = ADJ[adj], [x, y, z] = vals(), mx = Math.max(x, y, z), tops = P.map((p, i) => i).filter(i => P[i].val === mx);
  WHO.forEach((w, i) => { $(w[3] + 'L').textContent = a[4](P[i].val); P[i].lbl.set(w[0] + '　' + a[4](P[i].val)); });
  const s1 = x === y ? 'Ken is as ' + a[0] + ' as Emi.' : x > y ? 'Ken is ' + a[1] + ' than Emi.' : 'Emi is ' + a[1] + ' than Ken.', j1 = x === y ? 'ケンは、エミと同じくらい' + a[3] + '。' : (x > y ? 'ケンは、エミより' : 'エミは、ケンより') + a[3] + '。';
  const s2 = tops.length === 1 ? WHO[tops[0]][0] + ' is ' + a[2] + ' of the three.' : tops.map(i => WHO[i][0]).join(' and ') + ' are ' + a[2] + ' of the three.', j2 = tops.map(i => WHO[i][1]).join('と') + 'は、3人の中でいちばん' + a[3] + '。';
  const s3 = x === y ? 'Ken is not ' + a[1] + ' than Emi.' : x > y ? 'Emi is not as ' + a[0] + ' as Ken.' : 'Ken is not as ' + a[0] + ' as Emi.', j3 = x === y ? 'ケンは、エミより' + a[3] + 'わけではない。' : (x > y ? 'エミは、ケンほど' : 'ケンは、エミほど') + a[3].replace('高い', '高くない').replace('速い', '速くない').replace('いそがしい', 'いそがしくない').replace('人気がある', '人気がない') + '。';
  sent = s1 + ' ' + s2; top = tops.length === 1 ? tops[0] : -1;
  $('big').textContent = s1; $('sub').textContent = j1;
  $('sS').textContent = s2; $('sN').textContent = s3; $('sF').textContent = a[0] + ' − ' + a[1] + ' − ' + a[2];
  $('resNote').innerHTML = '<strong>2つをくらべるときは「比較級 ＋ than」、3つ以上の中でいちばんのときは「the ＋ 最上級 ＋ of / in」を使います。</strong><br>'
    + '・比較級：' + s1 + '（' + j1 + '）<br>・最上級：' + s2 + '（' + j2 + '）<br>・as 〜 as の否定：' + s3 + '（' + j3 + '）<br>'
    + '<b>' + a[0] + '</b> の変化：' + a[0] + ' − ' + a[1] + ' − ' + a[2] + '（' + a[5] + '）<br>'
    + '同じくらいのときは <b>as ' + a[0] + ' as</b> を使います。スライダーでケンとエミを同じ数にしてみましょう。<br><span style="font-size:12.5px">※ 「3人の中で」は of the three、「クラスの中で」のように場所やはんいを言うときは in my class を使います。数字は、練習のための例です。</span>';
  window.SHARE = s1 + ' ' + s2 + '\n英語の比較（比較級・最上級）を3Dで動かして確かめる👇';
}
function change() { A.stop(); P.forEach((p, i) => { p.val = +$(WHO[i][3]).value; if (adj === 'busy' || adj === 'popular') p.show = p.val; }); stacks(); info(); if (top >= 0) { crownY = 6; A.run(0.9, k => crownY = 6 * (1 - k), { e: ease.bounce }); } goalL.visible = adj === 'fast'; }
function play() {
  A.stop(); info();
  if (adj === 'fast') { P.forEach(p => p.run = 0); const T = P.map(p => 11.5 - p.val * 0.45), mn = Math.min(...T); crownY = 9; let done = false;
    A.run(Math.max(...T) / mn * 3, (k, raw) => { const sec = raw * Math.max(...T) / mn * 3; P.forEach((p, i) => p.run = Math.min(7, sec / (T[i] / mn * 3) * 7)); if (!done && sec >= 3) { done = true; A.run(0.8, kk => crownY = 6 * (1 - kk), { e: ease.bounce }); if (top >= 0) burst(v, [PX[top], 3, 7], { n: 50 }); } }, { e: ease.lin, delay: 0.5, done: () => A.wait(1.4, () => A.run(0.8, k => P.forEach(p => p.run = 7 * (1 - k)))) }); }
  else { P.forEach((p, i) => { const to = p.val; p.val = 1; p.show = 1; A.wait(0.3 + i * 0.6, () => { p.val = to; if (adj !== 'tall') { p.show = 1; A.run(0.5, k => { p.show = 1 + (to - 1) * k; stacks(); }, { e: ease.out }); } }); }); stacks(); crownY = 9;
    A.wait(2.3, () => { A.run(0.9, k => crownY = 9 * (1 - k), { e: ease.bounce, done: () => { if (top >= 0) burst(v, [PX[top], 4, 0], { n: 50 }); } }); }); }
  if ($('snd').checked) speak();
}
$('adj').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; adj = b.dataset.k; $('adj').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); P.forEach(p => p.run = 0); change(); play(); });
WHO.forEach(w => $(w[3]).addEventListener('input', change)); $('playBtn').addEventListener('click', play); $('say').addEventListener('click', speak);
change(); A.wait(0.6, play);
