import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI, U = 0.12;   // 1m → 0.12
// 400mトラック（標準）：直線 84.39m、曲走路の半径 36.50m、レーン幅 1.22m。1レーンは内側の線から30cm、2レーンからは20cm外を測る
const L = 84.39, R0 = 36.5, LW = 1.22, NL = 8;
const rOf = n => R0 + LW * (n - 1) + (n === 1 ? 0.3 : 0.2), lapOf = n => 2 * L + 2 * PI * rOf(n);
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0, 0], dist: 46, th: 0, ph: 0.7 }, top: { tgt: [0, 0, 0], dist: 46, th: 0, ph: 1.45 }, start: { tgt: [7, 0, 4.6], dist: 14, th: 0.9, ph: 0.45 } },
  camRow: '#camRow', bg: 0xe6ece4, minDist: 5, maxDist: 110, shadows: false,
});
const { scene } = v;
const world = new THREE.Group(); world.scale.setScalar(U); scene.add(world);
const g0 = new THREE.Mesh(new THREE.PlaneGeometry(260, 180), mat(0x9dbb7f)); g0.rotation.x = -PI / 2; g0.position.y = -0.05; world.add(g0);
const stadium = r => { const s = new THREE.Shape(); s.moveTo(-L / 2, -r); s.lineTo(L / 2, -r); s.absarc(L / 2, 0, r, -PI / 2, PI / 2, false); s.lineTo(-L / 2, r); s.absarc(-L / 2, 0, r, PI / 2, PI * 1.5, false); return s; };
{ const s = stadium(R0 + LW * NL); s.holes.push(stadium(R0)); const m = new THREE.Mesh(new THREE.ShapeGeometry(s, 48), mat(0xc8553d)); m.rotation.x = -PI / 2; world.add(m);
  const ch = new THREE.Mesh(new THREE.PlaneGeometry(22, LW * NL), mat(0xc8553d)); ch.rotation.x = -PI / 2; ch.position.set(-L / 2 - 11, 0, R0 + LW * NL / 2); world.add(ch);   // 100mの直線の走路
  for (let k = 0; k <= NL; k++) { const pts = stadium(R0 + LW * k).getPoints(48).map(p => new THREE.Vector3(p.x, 0.03, -p.y)); pts.push(pts[0]); world.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0xffffff })));
    world.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-L / 2 - 22, 0.03, R0 + LW * k), new THREE.Vector3(-L / 2, 0.03, R0 + LW * k)]), new THREE.LineBasicMaterial({ color: 0xffffff }))); }
  const fin = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.05, LW * NL), mat(0xffffff)); fin.position.set(L / 2, 0.04, R0 + LW * NL / 2); world.add(fin); }
v.label('フィニッシュ', [L / 2 * U, 0.6, (R0 + LW * NL + 3) * U], { accent: true });
// フィニッシュから「うしろ向きに」d メートルもどった位置（n レーン）。走る向きは左回り
function posBack(n, d, straight) {
  const r = rOf(n); if (straight) return [L / 2 - d, r, 0];
  if (d <= L) return [L / 2 - d, r, 0];
  d -= L; if (d <= PI * r) { const f = d / r; return [-L / 2 - r * Math.sin(f), r * Math.cos(f), f]; }
  d -= PI * r; if (d <= L) return [-L / 2 + d, -r, PI];
  d -= L; const f = d / r; return [L / 2 + r * Math.sin(f), -r * Math.cos(f), PI + f];
}
const RC = [0xd6352b, 0xe9a23b, 0xe3c33d, 0x6fb36a, 0x3fb5a8, 0x4f9fd8, 0x9a7fd1, 0xc77fb0];
const runners = [], marks = [];
for (let n = 1; n <= NL; n++) { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.45, 1.0, 4, 10), mat(RC[n - 1])); world.add(b); runners.push(b); const m = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.06, LW * 0.92), mat(0xffffff)); world.add(m); marks.push(m); }
const lab = Array.from({ length: NL }, () => v.label('', [0, 0, 0]));
$('race').innerHTML = '<button data-d="100">100m（直線）</button><button data-d="200">200m</button><button data-d="400" class="on">400m</button>';
$('lanes').innerHTML = Array.from({ length: NL }, (_, i) => '<button data-n="' + (i + 1) + '"' + (i === 3 ? ' class="on"' : '') + '>' + (i + 1) + 'レーン</button>').join('');
let dist = 400, lane = 4, run = 0, running = false;
const stag = n => dist === 100 ? 0 : (dist / 200) * PI * (rOf(n) - rOf(1));   // 曲走路1つにつき π×(半径の差)
function place() {
  for (let n = 1; n <= NL; n++) { const [x, z] = posBack(n, dist - run, dist === 100), [mx, mz, f] = posBack(n, dist, dist === 100);
    runners[n - 1].position.set(x, 0.95, z); runners[n - 1].scale.setScalar(n === lane ? 1.5 : 1);
    marks[n - 1].position.set(mx, 0.05, mz); marks[n - 1].rotation.y = dist === 100 ? 0 : -f;
    lab[n - 1].set(n + (dist === 100 ? '' : n === 1 ? '（基準）' : ' ＋' + stag(n).toFixed(2) + 'm')); lab[n - 1].at(mx * U, 0.5, mz * U); }
}
function draw() {
  place(); const s = stag(lane), r = rOf(lane), per = PI * (rOf(2 + 1) - rOf(2));
  $('big').textContent = dist === 100 ? '0' : s.toFixed(2); $('sub').textContent = dist === 100 ? '100mは直線だけを走るので、スタートは横1列（ずらしません）' : dist + 'm走で、' + lane + 'レーンのスタートは、1レーンより ' + s.toFixed(2) + ' m 前';
  $('sR').textContent = r.toFixed(2) + ' m'; $('sL').textContent = lapOf(lane).toFixed(2) + ' m'; $('sD').textContent = dist === 100 ? '0 m' : (stag(Math.min(8, lane + 1)) - stag(Math.min(8, lane + 1) - 1)).toFixed(2) + ' m';
  $('resNote').innerHTML = dist === 100 ? '<strong>直線だけなら、どのレーンも同じ長さ。</strong><br>100m走は直線の走路だけを使うので、スタートの位置は横1列にそろいます。200mや400mに切りかえて、ちがいを見てみましょう。'
    : '<strong>外がわのレーンほど、1周が長い。だから、スタートを前にずらす。</strong><br>カーブ（曲走路）は半円です。半円の長さは π×半径 なので、外がわのレーンほど長くなります。' + lane + 'レーンの走る線の半径は ' + r.toFixed(2) + 'm、1周は ' + lapOf(lane).toFixed(2) + 'm で、1レーン（400.00m）より ' + (lapOf(lane) - lapOf(1)).toFixed(2) + 'm 長くなります。<br>' + dist + 'm走ではカーブを ' + (dist / 200) + ' つ走るので、ずらす長さは <b>π×（半径の差）×' + (dist / 200) + '</b>＝π×' + (r - rOf(1)).toFixed(2) + '×' + (dist / 200) + '＝<b>' + s.toFixed(2) + 'm</b>。<br>となりのレーンとの差は、レーンの幅（1.22m）で決まります：π×1.22×' + (dist / 200) + '＝約' + (per * dist / 200).toFixed(2) + 'm（1レーンと2レーンの間だけは、測る位置のちがいで約' + stag(2).toFixed(2) + 'm）。直線の長さや、トラックの大きさには関係しません。<br><span style="font-size:12.5px">※ 標準の400mトラック（直線84.39m・半径36.50m・レーン幅1.22m）で計算しています。学校の200mトラックなどでは、半径とレーン幅が変わるので、ずらす長さも変わります。</span>';
  window.SHARE = dist === 100 ? '100m走のスタートは横1列。では400m走は？🏃\nトラックのスタート位置を3Dで👇' : dist + 'm走、' + lane + 'レーンのスタートは1レーンより' + s.toFixed(2) + 'm前🏃\nなぜずらす？を3Dで確かめる👇';
}
$('race').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; dist = +b.dataset.d; run = 0; running = false; $('race').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); draw(); });
$('lanes').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; lane = +b.dataset.n; $('lanes').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); draw(); });
$('playBtn').onclick = () => { run = 0; running = true; };
$('resetBtn').onclick = () => { run = 0; running = false; place(); };
v.onFrame((t, dt) => { if (!running) return; run = Math.min(dist, run + dt * dist / 9); place(); if (run >= dist) running = false; });
draw();
