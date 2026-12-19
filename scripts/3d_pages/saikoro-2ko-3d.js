import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, burst, sprite } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [1.5, 1, 0], dist: 25, th: 0.55, ph: 0.6 }, top: { tgt: [1.5, 0, 0], dist: 25, th: 0, ph: 1.45 }, dice: { tgt: [7.5, 0.6, 0], dist: 11, th: 0.4, ph: 0.5 } },
  camRow: '#camRow', bg: 0xf1f0ec, minDist: 6, maxDist: 60,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(70, 70), mat(0xe9e5dc)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
// さいころ（目の絵をかいた立方体）
function face(n, bg, dot) { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); g.fillStyle = bg; g.fillRect(0, 0, 128, 128); g.fillStyle = n === 1 ? '#d6352b' : dot;
  const P = { 1: [[64, 64]], 2: [[36, 36], [92, 92]], 3: [[32, 32], [64, 64], [96, 96]], 4: [[36, 36], [92, 36], [36, 92], [92, 92]], 5: [[34, 34], [94, 34], [64, 64], [34, 94], [94, 94]], 6: [[36, 30], [92, 30], [36, 64], [92, 64], [36, 98], [92, 98]] }[n];
  P.forEach(([x, y]) => { g.beginPath(); g.arc(x, y, n === 1 ? 17 : 12, 0, 7); g.fill(); }); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const UP = { 1: [0, 0], 6: [PI, 0], 2: [-PI / 2, 0], 5: [PI / 2, 0], 3: [0, PI / 2], 4: [0, -PI / 2] };   // その目を上にする回し方 [x, z]
function die(bg, dot) { const g = new THREE.Group(), m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), [3, 4, 1, 6, 2, 5].map(n => new THREE.MeshStandardMaterial({ map: face(n, bg, dot), roughness: 0.5 }))); m.castShadow = true; g.add(m); g.userData.m = m; scene.add(g); return g; }
const dA = die('#e2574c', '#ffffff'), dB = die('#3f8fd8', '#ffffff');
const tray = new THREE.Mesh(new THREE.BoxGeometry(4.6, 0.2, 5), mat(0x3d6b4f)); tray.position.set(7.6, 0.1, 0); tray.receiveShadow = true; scene.add(tray);
// 6×6 の表（たて＝赤、横＝青）
const S = 1.15, cell = (a, b) => [(b - 3.5) * S - 2.2, (a - 3.5) * S], tiles = [], bars = [], cnt = Array.from({ length: 7 }, () => Array(7).fill(0));
for (let a = 1; a <= 6; a++) for (let b = 1; b <= 6; b++) { const [x, z] = cell(a, b);
  const t = new THREE.Mesh(new THREE.BoxGeometry(S * 0.96, 0.12, S * 0.96), mat(0xffffff)); t.position.set(x, 0.06, z); t.receiveShadow = true; scene.add(t); tiles.push({ t, a, b });
  const bar = new THREE.Mesh(new THREE.BoxGeometry(S * 0.62, 1, S * 0.62), mat(0x2c6b86)); bar.position.set(x, 0.12, z); bar.scale.y = 0.0001; bar.castShadow = true; scene.add(bar); bars.push({ bar, a, b, h: 0 });
  const s = sprite(String(a + b), { size: 0.36, color: '#8a8f98' }); s.position.set(x - S * 0.3, 0.16, z + S * 0.3); scene.add(s); }
for (let i = 1; i <= 6; i++) { const r = sprite(String(i), { size: 0.6, color: '#fff', bg: '#e2574c' }); r.position.set(cell(i, 1)[0] - S * 0.95, 0.4, cell(i, 1)[1]); scene.add(r); const b = sprite(String(i), { size: 0.6, color: '#fff', bg: '#3f8fd8' }); b.position.set(cell(1, i)[0], 0.4, cell(1, i)[1] - S * 0.95); scene.add(b); }
v.label('赤いさいころの目', [cell(3, 1)[0] - S * 2, 0.5, 0.6], { sub: true }); v.label('青いさいころの目', [cell(1, 3)[0] + 0.6, 0.5, cell(1, 1)[1] - S * 1.7], { sub: true });
const EV = { s7: ['和が 7', (a, b) => a + b === 7], s10: ['和が 10 以上', (a, b) => a + b >= 10], s4: ['和が 4 以下', (a, b) => a + b <= 4], zoro: ['同じ目（ぞろ目）', (a, b) => a === b], odd: ['積が奇数', (a, b) => a * b % 2 === 1], six: ['少なくとも1つは 6', (a, b) => a === 6 || b === 6] };
$('ev').innerHTML = Object.entries(EV).map(([k, e], i) => '<button data-k="' + k + '"' + (i ? '' : ' class="on"') + '>' + e[0] + '</button>').join('');
let cur = 's7', N = 0, hit = 0, last = [1, 1];
const gcd = (a, b) => b ? gcd(b, a % b) : a, pct = x => (x * 100).toFixed(1) + '%';
function paint() { tiles.forEach(o => o.t.material.color.setHex(EV[cur][1](o.a, o.b) ? 0xf5c84c : 0xffffff)); bars.forEach(o => o.bar.material.color.setHex(EV[cur][1](o.a, o.b) ? 0xd6352b : 0x2c6b86)); hit = 0; for (let a = 1; a <= 6; a++) for (let b = 1; b <= 6; b++) if (EV[cur][1](a, b)) hit += cnt[a][b]; info(); }
function heights(animate) { let mx = 1; bars.forEach(o => mx = Math.max(mx, cnt[o.a][o.b])); const u = Math.min(0.45, 4.5 / mx);
  bars.forEach(o => { const to = cnt[o.a][o.b] * u; if (Math.abs(to - o.h) < 1e-4) return; const from = o.h; o.h = to; const set = h => { o.bar.scale.y = Math.max(0.0001, h); o.bar.position.y = 0.12 + h / 2; }; animate ? A.run(0.4, k => set(from + (to - from) * k), { e: ease.back }) : set(to); }); }
function info() {
  let ok = 0; for (let a = 1; a <= 6; a++) for (let b = 1; b <= 6; b++) if (EV[cur][1](a, b)) ok++; const g = gcd(ok, 36);
  $('big').textContent = ok / g + '/' + 36 / g; $('sub').textContent = '「' + EV[cur][0] + '」になる確率（36通りのうち ' + ok + ' 通り）';
  $('sT').textContent = ok + '/36 ≒ ' + pct(ok / 36); $('sE').textContent = N ? hit + ' / ' + N + ' 回 ＝ ' + pct(hit / N) : 'まだふっていません'; $('sN').textContent = N + ' 回（さいごは 赤' + last[0] + '・青' + last[1] + '）';
  $('resNote').innerHTML = '<strong>2つのさいころの目の出方は、全部で 6 × 6 ＝ 36 通り。どれも同じ程度に起こりやすいと考えられます。</strong><br>黄色のますが「' + EV[cur][0] + '」になる出方で、' + ok + ' 通りあります。確率は ' + ok + '/36' + (g > 1 ? ' ＝ <b>' + ok / g + '/' + 36 / g + '</b>' : '') + ' です。<br>'
    + (N ? 'いままでに ' + N + ' 回ふって、' + hit + ' 回起こりました（' + pct(hit / N) + '）。回数が少ないうちは、理論の確率（' + pct(ok / 36) + '）からずれます。回数をふやすほど、理論の値に近づいていきます。' : '「100回ふる」を何回かおして、実験の割合が理論の確率に近づいていく様子を見てみましょう。')
    + '<br><span style="font-size:12.5px">※ 赤と青は別のさいころなので、（赤1・青2）と（赤2・青1）は別の出方として数えます。ますの小さい数字は、2つの目の和です。さいころの目は、乱数で決めています。</span>';
  window.SHARE = '2つのさいころで「' + EV[cur][0] + '」になる確率は' + ok / g + '/' + 36 / g + '🎲\n36通りの表と実験を3Dで確かめる👇';
}
function setDie(d, n, k, sp, x, z) { const [rx, rz] = UP[n]; d.userData.m.rotation.set(rx + (1 - k) * sp[0], 0, rz + (1 - k) * sp[1]); d.rotation.y = sp[2] * (1 - k) + sp[3]; d.position.set(x + (1 - k) * 2.2, 0.7 + Math.abs(Math.sin(k * PI * 2.5)) * (1 - k) * 2.4, z + (1 - k) * sp[4]); }
const rnd6 = () => 1 + Math.floor(Math.random() * 6), spin = () => [(Math.random() + 1) * 6 * (Math.random() < 0.5 ? -1 : 1), (Math.random() + 1) * 6, (Math.random() - 0.5) * 8, (Math.random() - 0.5) * 0.8, (Math.random() - 0.5) * 2];
function roll(times) {
  A.stop(); const res = Array.from({ length: times }, () => [rnd6(), rnd6()]), sA = spin(), sB = spin(), fin = res[times - 1]; let done = 0;
  A.run(times > 1 ? 2.2 : 1.1, k => { setDie(dA, fin[0], k, sA, 7.0, -0.9); setDie(dB, fin[1], k, sB, 8.2, 0.9);
    if (times > 1) { const upto = Math.floor(k * times); while (done < upto) { const [a, b] = res[done++]; cnt[a][b]++; N++; last = [a, b]; } heights(false); paint(); } },
  { e: ease.out, done: () => { if (times === 1) { const [a, b] = fin; cnt[a][b]++; N++; last = fin; heights(true); const [x, z] = cell(a, b); burst(v, [x, 0.8, z], { n: 24, speed: 3, colors: EV[cur][1](a, b) ? [0xf5c84c, 0xd6352b] : [0x9aa3ad, 0xffffff] }); } else { while (done < times) { const [a, b] = res[done++]; cnt[a][b]++; N++; last = [a, b]; } heights(false); } paint(); } });
}
$('ev').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.k; $('ev').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); paint(); });
$('roll1').addEventListener('click', () => roll(1)); $('roll100').addEventListener('click', () => roll(100));
$('resetBtn').addEventListener('click', () => { A.stop(); for (let a = 1; a <= 6; a++) cnt[a].fill(0); N = 0; last = [1, 1]; heights(false); paint(); });
setDie(dA, 1, 1, [0, 0, 0, 0.3, 0], 7.0, -0.9); setDie(dB, 1, 1, [0, 0, 0, -0.2, 0], 8.2, 0.9); paint(); A.wait(0.6, () => roll(1));
